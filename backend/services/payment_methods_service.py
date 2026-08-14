from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.payment_methods import PaymentMethod


class PaymentMethodsService:

    @staticmethod
    def create_payment_method(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del metodo de pago")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        method = PaymentMethod(
            name=name,
            description=data.get("description"),
        )

        db.session.add(method)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el metodo de pago: name debe ser unico")

        return method

    @staticmethod
    def get_payment_method(id_payment_method):
        return PaymentMethod.query.get(id_payment_method)

    @staticmethod
    def update_payment_method(id_payment_method, data):
        method = PaymentMethod.query.get(id_payment_method)
        if not method:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            method.name = str(data["name"]).strip()
        if "description" in data:
            method.description = data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el metodo de pago: name debe ser unico")

        return method

    @staticmethod
    def delete_payment_method(id_payment_method):
        method = PaymentMethod.query.get(id_payment_method)
        if not method:
            return None

        db.session.delete(method)
        db.session.commit()
        return True

    @staticmethod
    def list_payment_methods():
        return PaymentMethod.query.order_by(PaymentMethod.id_payment_method.asc()).all()
