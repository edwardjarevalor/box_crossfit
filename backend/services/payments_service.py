from datetime import date, datetime, time

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.invoices import Invoice
from backend.models.memberships import Membership
from backend.models.payments import Payment
from backend.models.status_invoices import StatusInvoice
from backend.models.status_payments import StatusPayment
from backend.services.athlete_status_service import recalculate_athlete_status


class PaymentsService:

    @staticmethod
    def _parse_date(value, field_name):
        if value in (None, ""):
            raise ValueError(f"{field_name} es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD")

    @staticmethod
    def _default_status_payment_id():
        status = (
            StatusPayment.query.filter(StatusPayment.name.in_(["Completed", "Paid"]))
            .order_by(StatusPayment.id_status_payment.asc())
            .first()
        )
        if not status:
            status = StatusPayment.query.order_by(StatusPayment.id_status_payment.asc()).first()
        return status.id_status_payment if status else None

    @staticmethod
    def _default_status_invoice_paid_id():
        status = (
            StatusInvoice.query.filter(StatusInvoice.name_status.in_(["Pagada", "Paid"]))
            .order_by(StatusInvoice.id_status.asc())
            .first()
        )
        if not status:
            status = StatusInvoice.query.order_by(StatusInvoice.id_status.asc()).first()
        return status.id_status if status else None

    @staticmethod
    def _create_invoice_from_payment(id_membership, amount, payment_date):
        membership = Membership.query.get(id_membership)
        if not membership:
            raise ValueError("Membresia no encontrada para generar factura")

        status_invoice_id = PaymentsService._default_status_invoice_paid_id()
        if not status_invoice_id:
            raise ValueError("No existe estatus de factura para generar factura automatica")

        payment_dt = datetime.combine(payment_date, time.min)
        invoice = Invoice(
            id_athlete=membership.id_athlete,
            id_membership=membership.id_membership,
            total_amount=amount,
            id_status_invoice=status_invoice_id,
            issue_date=payment_dt,
            due_date=payment_dt,
        )
        db.session.add(invoice)
        db.session.flush()
        return invoice.id_invoice

    @staticmethod
    def create_payment(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos del pago")

        required_fields = ["id_membership", "id_payment_method", "amount", "date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        amount = float(data.get("amount"))
        if amount <= 0:
            raise ValueError("amount debe ser mayor que 0")

        payment_date = PaymentsService._parse_date(data.get("date"), "date")

        status_payment_id = data.get("id_status_payment")
        if status_payment_id in (None, ""):
            status_payment_id = PaymentsService._default_status_payment_id()

        if not status_payment_id:
            raise ValueError("No existe estatus de pago para asignar")

        PaymentsService._validate_references(
            data.get("id_membership"), data.get("id_invoice"), actor
        )

        invoice_id = data.get("id_invoice")
        if invoice_id in (None, ""):
            invoice_id = PaymentsService._create_invoice_from_payment(
                id_membership=data.get("id_membership"),
                amount=amount,
                payment_date=payment_date,
            )

        payment = Payment(
            id_membership=data.get("id_membership"),
            id_payment_method=data.get("id_payment_method"),
            id_status_payment=status_payment_id,
            id_invoice=invoice_id,
            amount=amount,
            date=payment_date,
            receipt_url=data.get("receipt_url"),
        )

        db.session.add(payment)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el pago: valida membresia, metodo, estatus e invoice")

        PaymentsService._mark_invoice_paid_if_completed(payment)
        PaymentsService._recalculate_status_for_payment(payment)

        return payment

    @staticmethod
    def get_payment(id_payment, actor=None):
        return PaymentsService._query_in_scope(actor).filter(Payment.id_payment == id_payment).first()

    @staticmethod
    def update_payment(id_payment, data, actor=None):
        payment = PaymentsService.get_payment(id_payment, actor=actor)
        if not payment:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")
        PaymentsService._validate_references(
            data.get("id_membership", payment.id_membership),
            data.get("id_invoice", payment.id_invoice),
            actor,
        )

        for field in ("id_membership", "id_payment_method", "id_status_payment", "id_invoice"):
            if field in data:
                setattr(payment, field, data[field])

        if "amount" in data:
            payment.amount = float(data.get("amount"))
            if payment.amount <= 0:
                raise ValueError("amount debe ser mayor que 0")

        if "date" in data:
            payment.date = PaymentsService._parse_date(data.get("date"), "date")

        if "receipt_url" in data:
            payment.receipt_url = data.get("receipt_url")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el pago")

        PaymentsService._mark_invoice_paid_if_completed(payment)
        PaymentsService._recalculate_status_for_payment(payment)

        return payment

    @staticmethod
    def delete_payment(id_payment, actor=None):
        payment = PaymentsService.get_payment(id_payment, actor=actor)
        if not payment:
            return None

        id_athlete = payment.invoice.id_athlete if payment.invoice else None

        db.session.delete(payment)
        db.session.commit()

        if id_athlete is not None:
            recalculate_athlete_status(id_athlete)

        return True

    @staticmethod
    def list_payments(actor=None):
        return PaymentsService._query_in_scope(actor).order_by(Payment.id_payment.asc()).all()

    @staticmethod
    def _query_in_scope(actor=None):
        query = Payment.query
        if actor is not None:
            query = query.join(Membership).join(Athlete).filter(Athlete.id_box == actor.id_box)
        return query

    @staticmethod
    def _validate_references(id_membership, id_invoice, actor=None):
        membership = Membership.query.get(id_membership)
        if not membership:
            raise ValueError("La membresia seleccionada no existe")
        athlete = Athlete.query.get(membership.id_athlete)
        if actor is not None and (not athlete or athlete.id_box != actor.id_box):
            raise ValueError("La membresia seleccionada no pertenece a tu box")
        if id_invoice not in (None, ""):
            invoice = Invoice.query.get(id_invoice)
            if not invoice or invoice.id_membership != membership.id_membership:
                raise ValueError("La factura seleccionada no pertenece a la membresia")

    @staticmethod
    def _mark_invoice_paid_if_completed(payment):
        """Si el pago quedo completado, marca su factura asociada como Pagada."""
        if not payment.invoice or not payment.status:
            return

        status_name = (payment.status.name or "").strip().lower()
        if status_name not in ("completed", "paid", "completado", "pagado"):
            return

        paid_status_id = PaymentsService._default_status_invoice_paid_id()
        if paid_status_id and payment.invoice.id_status_invoice != paid_status_id:
            payment.invoice.id_status_invoice = paid_status_id
            db.session.commit()

    @staticmethod
    def _recalculate_status_for_payment(payment):
        if payment.invoice:
            recalculate_athlete_status(payment.invoice.id_athlete)
