from datetime import date

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.discounts import Discount
from backend.models.payments import Payment
from backend.models.payment_discounts import PaymentDiscount
from backend.models.status_discounts import StatusDiscount


class PaymentDiscountsService:

    @staticmethod
    def _is_discount_active(id_status_discount):
        status = StatusDiscount.query.get(id_status_discount)
        if not status:
            return False
        return (status.description or "").strip().lower() == "active"

    @staticmethod
    def _validate_discount_rules(discount, payment_amount, payment_date, application_rule):
        if not PaymentDiscountsService._is_discount_active(discount.id_status_discount):
            raise ValueError("El descuento no esta activo")

        expected_rule = (discount.application_rule or "all").strip().lower()
        incoming_rule = (application_rule or "payment").strip().lower()
        if expected_rule not in {"all", incoming_rule}:
            raise ValueError("La regla de aplicacion del descuento no coincide")

        target_date = payment_date or date.today()
        if discount.valid_from and target_date < discount.valid_from:
            raise ValueError("El descuento todavia no esta vigente")
        if discount.valid_until and target_date > discount.valid_until:
            raise ValueError("El descuento ya no esta vigente")

        if discount.min_payment_amount is not None and payment_amount < float(discount.min_payment_amount):
            raise ValueError("El pago no cumple el monto minimo para este descuento")

    @staticmethod
    def _default_status_discount_id():
        status = (
            StatusDiscount.query.filter_by(description="Active")
            .order_by(StatusDiscount.id_status_discount.asc())
            .first()
        )
        if not status:
            status = StatusDiscount.query.order_by(StatusDiscount.id_status_discount.asc()).first()
        return status.id_status_discount if status else None

    @staticmethod
    def create_payment_discount(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del descuento aplicado")

        required_fields = ["id_payment"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        if data.get("percentage") in (None, "") and data.get("id_discount") in (None, ""):
            raise ValueError("Debes enviar percentage o id_discount")

        payment = Payment.query.get(data.get("id_payment"))
        if not payment:
            raise ValueError("Pago no encontrado")

        discount = None
        if data.get("id_discount") not in (None, ""):
            discount = Discount.query.get(data.get("id_discount"))
            if not discount:
                raise ValueError("Descuento no encontrado")

            PaymentDiscountsService._validate_discount_rules(
                discount,
                payment_amount=float(payment.amount),
                payment_date=payment.date,
                application_rule=data.get("application_rule", "payment"),
            )

        if data.get("percentage") in (None, ""):
            if discount.percentage is not None:
                percentage = float(discount.percentage)
            elif discount.amount is not None:
                if float(payment.amount) <= 0:
                    raise ValueError("No se puede calcular percentage con pago en 0")
                percentage = round((float(discount.amount) / float(payment.amount)) * 100, 2)
            else:
                raise ValueError("El descuento no tiene percentage ni amount")
        else:
            percentage = float(data.get("percentage"))

        if percentage < 0 or percentage > 100:
            raise ValueError("percentage debe estar entre 0 y 100")

        status_discount_id = data.get("id_status_discount")
        if status_discount_id in (None, ""):
            status_discount_id = PaymentDiscountsService._default_status_discount_id()

        if not status_discount_id:
            raise ValueError("No existe estatus de descuento para asignar")

        applied_discount = PaymentDiscount(
            id_payment=data.get("id_payment"),
            id_discount=data.get("id_discount"),
            id_status_discount=status_discount_id,
            percentage=percentage,
        )

        db.session.add(applied_discount)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo aplicar descuento: valida pago, descuento y estatus")

        return applied_discount

    @staticmethod
    def get_payment_discount(id_payment_discount):
        return PaymentDiscount.query.get(id_payment_discount)

    @staticmethod
    def update_payment_discount(id_payment_discount, data):
        applied_discount = PaymentDiscount.query.get(id_payment_discount)
        if not applied_discount:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_payment", "id_discount", "id_status_discount"):
            if field in data:
                setattr(applied_discount, field, data[field])

        if "percentage" in data:
            applied_discount.percentage = float(data.get("percentage"))
            if applied_discount.percentage < 0 or applied_discount.percentage > 100:
                raise ValueError("percentage debe estar entre 0 y 100")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el descuento aplicado")

        return applied_discount

    @staticmethod
    def delete_payment_discount(id_payment_discount):
        applied_discount = PaymentDiscount.query.get(id_payment_discount)
        if not applied_discount:
            return None

        db.session.delete(applied_discount)
        db.session.commit()
        return True

    @staticmethod
    def list_payment_discounts(id_payment=None):
        query = PaymentDiscount.query
        if id_payment is not None:
            query = query.filter_by(id_payment=id_payment)

        return query.order_by(PaymentDiscount.id_payment_discount.asc()).all()
