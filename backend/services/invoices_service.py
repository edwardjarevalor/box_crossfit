from datetime import date, datetime, time

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.discounts import Discount
from backend.models.invoices import Invoice
from backend.models.memberships import Membership
from backend.models.status_discounts import StatusDiscount
from backend.models.status_invoices import StatusInvoice
from backend.services.athlete_status_service import recalculate_athlete_status


class InvoicesService:

    @staticmethod
    def _period_start(membership, period_end):
        prior_invoice = (
            Invoice.query.filter(
                Invoice.id_membership == membership.id_membership,
                Invoice.period_end.is_not(None),
                Invoice.period_end < period_end,
            )
            .order_by(Invoice.period_end.desc())
            .first()
        )
        return prior_invoice.period_end if prior_invoice else membership.start_date

    @staticmethod
    def _active_discounts(id_box, invoice_date, subtotal):
        active_status = StatusDiscount.query.filter_by(description="Active").first()
        if not active_status:
            return []
        return Discount.query.filter(
            Discount.id_box == id_box,
            Discount.id_status_discount == active_status.id_status_discount,
            Discount.application_rule.in_(["all", "invoice", "membership"]),
            db.or_(Discount.valid_from.is_(None), Discount.valid_from <= invoice_date),
            db.or_(Discount.valid_until.is_(None), Discount.valid_until >= invoice_date),
            db.or_(Discount.min_payment_amount.is_(None), Discount.min_payment_amount <= subtotal),
        ).order_by(Discount.id_discount.asc()).all()

    @staticmethod
    def quote_membership_invoice(membership, period_end=None, invoice_date=None):
        period_end = period_end or membership.end_date
        invoice_date = invoice_date or date.today()
        period_start = InvoicesService._period_start(membership, period_end)
        monthly_price = float(membership.type.price or 0)
        is_new_membership = not Invoice.query.filter_by(id_membership=membership.id_membership).first()
        if is_new_membership:
            cycle_days = max((period_end - period_start).days + 1, 1)
            subtotal = round(monthly_price * cycle_days / 30, 2)
        else:
            subtotal = round(monthly_price, 2)

        discounts = InvoicesService._active_discounts(membership.athlete.id_box, invoice_date, subtotal)
        discount_amount = 0.0
        discount_names = []
        for discount in discounts:
            value = float(discount.amount or 0)
            if discount.percentage is not None:
                value += subtotal * float(discount.percentage) / 100
            discount_amount += value
            discount_names.append(discount.name_discount)

        discount_amount = round(min(discount_amount, subtotal), 2)
        return {
            "period_start": period_start,
            "period_end": period_end,
            "subtotal_amount": subtotal,
            "discount_amount": discount_amount,
            "discount_description": ", ".join(discount_names) or None,
            "total_amount": round(subtotal - discount_amount, 2),
        }

    @staticmethod
    def _assign_invoice_number(invoice):
        if not invoice.invoice_number:
            invoice.invoice_number = f"FAC-{invoice.id_invoice:06d}"

    @staticmethod
    def create_cycle_invoice(membership, issue_date=None):
        existing = Invoice.query.filter_by(
            id_membership=membership.id_membership,
            period_end=membership.end_date,
        ).first()
        if existing:
            return existing, False

        status_id = InvoicesService._default_status_invoice_id()
        if not status_id:
            raise ValueError("No existe estatus de factura para asignar")

        issue_date = issue_date or date.today()
        quote = InvoicesService.quote_membership_invoice(
            membership,
            membership.end_date,
            issue_date,
        )
        invoice = Invoice(
            id_athlete=membership.id_athlete,
            id_membership=membership.id_membership,
            total_amount=quote["total_amount"],
            subtotal_amount=quote["subtotal_amount"],
            discount_amount=quote["discount_amount"],
            discount_description=quote["discount_description"],
            id_status_invoice=status_id,
            issue_date=datetime.combine(issue_date, time.min),
            due_date=datetime.combine(membership.end_date, time.min),
            period_start=quote["period_start"],
            period_end=quote["period_end"],
        )
        db.session.add(invoice)
        db.session.flush()
        InvoicesService._assign_invoice_number(invoice)
        return invoice, True

    @staticmethod
    def _parse_date_to_datetime(value, field_name):
        if value in (None, ""):
            raise ValueError(f"{field_name} es requerido")

        if isinstance(value, datetime):
            return value

        raw = str(value).strip()
        try:
            parsed = datetime.strptime(raw, "%Y-%m-%d")
            return datetime.combine(parsed.date(), time.min)
        except ValueError:
            pass

        try:
            return datetime.fromisoformat(raw)
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD o ISO datetime")

    @staticmethod
    def _default_status_invoice_id():
        status = (
            StatusInvoice.query.filter(StatusInvoice.name_status.in_(["No pagada", "Pending", "Pendiente"]))
            .order_by(StatusInvoice.id_status.asc())
            .first()
        )
        if not status:
            status = StatusInvoice.query.order_by(StatusInvoice.id_status.asc()).first()
        return status.id_status if status else None

    @staticmethod
    def create_invoice(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la factura")

        required_fields = ["id_athlete", "id_membership", "due_date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        id_status_invoice = data.get("id_status_invoice")
        if id_status_invoice in (None, ""):
            id_status_invoice = InvoicesService._default_status_invoice_id()

        if not id_status_invoice:
            raise ValueError("No existe estatus de factura para asignar")
        membership = InvoicesService._validate_references(
            data.get("id_athlete"), data.get("id_membership"), actor
        )
        due_date = InvoicesService._parse_date_to_datetime(data.get("due_date"), "due_date")
        quote = InvoicesService.quote_membership_invoice(membership, due_date.date())
        total_amount = float(data.get("total_amount", quote["total_amount"]))
        if total_amount < 0:
            raise ValueError("total_amount no puede ser negativo")

        issue_date_input = data.get("issue_date")
        issue_date = None
        if issue_date_input not in (None, ""):
            issue_date = InvoicesService._parse_date_to_datetime(issue_date_input, "issue_date")

        invoice = Invoice(
            id_athlete=data.get("id_athlete"),
            id_membership=data.get("id_membership"),
            total_amount=total_amount,
            subtotal_amount=data.get("subtotal_amount", quote["subtotal_amount"]),
            discount_amount=data.get("discount_amount", quote["discount_amount"]),
            discount_description=data.get("discount_description", quote["discount_description"]),
            id_status_invoice=id_status_invoice,
            due_date=due_date,
            period_start=quote["period_start"],
            period_end=quote["period_end"],
        )
        if issue_date is not None:
            invoice.issue_date = issue_date

        db.session.add(invoice)
        try:
            db.session.flush()
            InvoicesService._assign_invoice_number(invoice)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la factura: valida atleta, membresia y estatus")

        recalculate_athlete_status(invoice.id_athlete)

        return invoice

    @staticmethod
    def get_invoice(id_invoice, actor=None):
        return InvoicesService._query_in_scope(actor).filter(Invoice.id_invoice == id_invoice).first()

    @staticmethod
    def update_invoice(id_invoice, data, actor=None):
        invoice = InvoicesService.get_invoice(id_invoice, actor=actor)
        if not invoice:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")
        InvoicesService._validate_references(
            data.get("id_athlete", invoice.id_athlete),
            data.get("id_membership", invoice.id_membership),
            actor,
        )

        for field in ("id_athlete", "id_membership", "id_status_invoice"):
            if field in data:
                setattr(invoice, field, data[field])

        if "total_amount" in data:
            invoice.total_amount = float(data.get("total_amount"))
            if invoice.total_amount < 0:
                raise ValueError("total_amount no puede ser negativo")

        if "issue_date" in data and data.get("issue_date") not in (None, ""):
            invoice.issue_date = InvoicesService._parse_date_to_datetime(data.get("issue_date"), "issue_date")

        if "due_date" in data and data.get("due_date") not in (None, ""):
            invoice.due_date = InvoicesService._parse_date_to_datetime(data.get("due_date"), "due_date")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la factura")

        recalculate_athlete_status(invoice.id_athlete)

        return invoice

    @staticmethod
    def delete_invoice(id_invoice, actor=None):
        invoice = InvoicesService.get_invoice(id_invoice, actor=actor)
        if not invoice:
            return None

        id_athlete = invoice.id_athlete

        db.session.delete(invoice)
        db.session.commit()

        recalculate_athlete_status(id_athlete)

        return True

    @staticmethod
    def list_invoices(actor=None):
        return InvoicesService._query_in_scope(actor).order_by(Invoice.id_invoice.asc()).all()

    @staticmethod
    def serialize_invoice(invoice):
        payload = invoice.to_dict()
        membership = Membership.query.get(invoice.id_membership)
        if not membership:
            return payload

        members = membership.members or [membership.athlete]
        payload["membership_type"] = membership.type.name if membership.type else None
        payload["member_names"] = [
            f"{member.first_name} {member.last_name}" for member in members if member
        ]
        payload["description"] = (
            f"{payload['membership_type'] or 'Membresía'} · "
            f"{', '.join(payload['member_names'])} · "
            f"{payload.get('period_start') or ''} a {payload.get('period_end') or ''}"
        )
        return payload

    @staticmethod
    def _query_in_scope(actor=None):
        query = Invoice.query
        if actor is not None:
            query = query.join(Athlete).filter(Athlete.id_box == actor.id_box)
        return query

    @staticmethod
    def _validate_references(id_athlete, id_membership, actor=None):
        athlete = Athlete.query.get(id_athlete)
        membership = Membership.query.get(id_membership)
        member_ids = [member.id_athlete for member in membership.members] if membership else []
        if membership and not member_ids:
            member_ids = [membership.id_athlete]
        if not athlete or not membership or athlete.id_athlete not in member_ids:
            raise ValueError("La membresia seleccionada no pertenece al atleta")
        if actor is not None and athlete.id_box != actor.id_box:
            raise ValueError("El atleta seleccionado no pertenece a tu box")
        return membership
