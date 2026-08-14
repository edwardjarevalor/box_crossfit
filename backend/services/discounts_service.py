from datetime import date, datetime

from sqlalchemy import and_, or_
from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.discounts import Discount
from backend.models.status_discounts import StatusDiscount


class DiscountsService:

    ALLOWED_APPLICATION_RULES = {"all", "payment", "membership", "reservation", "invoice"}

    @staticmethod
    def _parse_date(value, field_name):
        if value in (None, ""):
            return None

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD")

    @staticmethod
    def _parse_application_rule(value):
        if value in (None, ""):
            return "all"
        parsed = str(value).strip().lower()
        if parsed not in DiscountsService.ALLOWED_APPLICATION_RULES:
            allowed = ", ".join(sorted(DiscountsService.ALLOWED_APPLICATION_RULES))
            raise ValueError(f"application_rule invalida. Valores permitidos: {allowed}")
        return parsed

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
    def create_discount(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del descuento")

        required_fields = ["id_box", "name_discount"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        percentage = data.get("percentage")
        amount = data.get("amount")
        if percentage in (None, "") and amount in (None, ""):
            raise ValueError("Debes enviar percentage o amount")

        if percentage not in (None, ""):
            percentage = float(percentage)
            if percentage < 0 or percentage > 100:
                raise ValueError("percentage debe estar entre 0 y 100")

        if amount not in (None, ""):
            amount = float(amount)
            if amount < 0:
                raise ValueError("amount no puede ser negativo")

        min_payment_amount = data.get("min_payment_amount")
        if min_payment_amount in (None, ""):
            min_payment_amount = None
        else:
            min_payment_amount = float(min_payment_amount)
            if min_payment_amount < 0:
                raise ValueError("min_payment_amount no puede ser negativo")

        valid_from = DiscountsService._parse_date(data.get("valid_from"), "valid_from")
        valid_until = DiscountsService._parse_date(data.get("valid_until"), "valid_until")
        if valid_from and valid_until and valid_until < valid_from:
            raise ValueError("valid_until no puede ser menor que valid_from")

        application_rule = DiscountsService._parse_application_rule(data.get("application_rule"))

        status_discount_id = data.get("id_status_discount")
        if status_discount_id in (None, ""):
            status_discount_id = DiscountsService._default_status_discount_id()

        if not status_discount_id:
            raise ValueError("No existe estatus de descuento para asignar")

        discount = Discount(
            id_box=data.get("id_box"),
            name_discount=(data.get("name_discount") or "").strip(),
            percentage=percentage,
            amount=amount,
            application_rule=application_rule,
            valid_from=valid_from,
            valid_until=valid_until,
            min_payment_amount=min_payment_amount,
            id_status_discount=status_discount_id,
        )

        db.session.add(discount)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el descuento: valida box y estatus")

        return discount

    @staticmethod
    def get_discount(id_discount):
        return Discount.query.get(id_discount)

    @staticmethod
    def update_discount(id_discount, data):
        discount = Discount.query.get(id_discount)
        if not discount:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_box", "id_status_discount"):
            if field in data:
                setattr(discount, field, data[field])

        if "name_discount" in data and data["name_discount"] is not None:
            discount.name_discount = str(data["name_discount"]).strip()

        if "percentage" in data:
            value = data["percentage"]
            discount.percentage = None if value in (None, "") else float(value)
            if discount.percentage is not None and (discount.percentage < 0 or discount.percentage > 100):
                raise ValueError("percentage debe estar entre 0 y 100")

        if "amount" in data:
            value = data["amount"]
            discount.amount = None if value in (None, "") else float(value)
            if discount.amount is not None and discount.amount < 0:
                raise ValueError("amount no puede ser negativo")

        if "application_rule" in data:
            discount.application_rule = DiscountsService._parse_application_rule(data.get("application_rule"))

        if "min_payment_amount" in data:
            value = data.get("min_payment_amount")
            discount.min_payment_amount = None if value in (None, "") else float(value)
            if discount.min_payment_amount is not None and discount.min_payment_amount < 0:
                raise ValueError("min_payment_amount no puede ser negativo")

        if "valid_from" in data:
            discount.valid_from = DiscountsService._parse_date(data.get("valid_from"), "valid_from")

        if "valid_until" in data:
            discount.valid_until = DiscountsService._parse_date(data.get("valid_until"), "valid_until")

        if discount.valid_from and discount.valid_until and discount.valid_until < discount.valid_from:
            raise ValueError("valid_until no puede ser menor que valid_from")

        if discount.percentage is None and discount.amount is None:
            raise ValueError("El descuento debe conservar percentage o amount")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el descuento")

        return discount

    @staticmethod
    def delete_discount(id_discount):
        discount = Discount.query.get(id_discount)
        if not discount:
            return None

        db.session.delete(discount)
        db.session.commit()
        return True

    @staticmethod
    def list_discounts(id_box=None, application_rule=None, active_only=False, on_date=None):
        query = Discount.query

        if id_box is not None:
            query = query.filter(Discount.id_box == id_box)

        if application_rule not in (None, ""):
            parsed_rule = DiscountsService._parse_application_rule(application_rule)
            query = query.filter(
                or_(Discount.application_rule == "all", Discount.application_rule == parsed_rule)
            )

        if active_only:
            status = StatusDiscount.query.filter_by(description="Active").first()
            if status:
                query = query.filter(Discount.id_status_discount == status.id_status_discount)

        if on_date not in (None, ""):
            target_date = DiscountsService._parse_date(on_date, "on_date")
            query = query.filter(
                and_(
                    or_(Discount.valid_from.is_(None), Discount.valid_from <= target_date),
                    or_(Discount.valid_until.is_(None), Discount.valid_until >= target_date),
                )
            )

        return query.order_by(Discount.id_discount.asc()).all()
