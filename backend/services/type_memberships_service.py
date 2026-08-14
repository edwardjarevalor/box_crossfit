from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.type_memberships import TypeMembership


class TypeMembershipsService:

    @staticmethod
    def _price_field(data, current=None):
        raw_price = data.get("price", current.price if current else 0)
        try:
            price = float(raw_price)
        except (TypeError, ValueError):
            raise ValueError("price debe ser un número")
        if price < 0:
            raise ValueError("price no puede ser negativo")
        return price

    @staticmethod
    def _plan_fields(data, current=None):
        plan_kind = str(data.get("plan_kind", current.plan_kind if current else "individual")).strip().lower()
        if plan_kind not in {"individual", "grupal"}:
            raise ValueError("plan_kind debe ser individual o grupal")

        raw_max_members = data.get("max_members", current.max_members if current else 1)
        try:
            max_members = int(raw_max_members)
        except (TypeError, ValueError):
            raise ValueError("max_members debe ser un entero")

        if plan_kind == "individual":
            max_members = 1
        elif max_members < 2:
            raise ValueError("Un plan grupal debe admitir al menos 2 integrantes")
        return plan_kind, max_members

    @staticmethod
    def create_type(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del tipo de membresia")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")
        plan_kind, max_members = TypeMembershipsService._plan_fields(data)
        price = TypeMembershipsService._price_field(data)

        membership_type = TypeMembership(
            name=name,
            description=data.get("description"),
            plan_kind=plan_kind,
            max_members=max_members,
            price=price,
        )

        db.session.add(membership_type)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el tipo de membresia: name debe ser unico")

        return membership_type

    @staticmethod
    def get_type(id_type):
        return TypeMembership.query.get(id_type)

    @staticmethod
    def update_type(id_type, data):
        membership_type = TypeMembership.query.get(id_type)
        if not membership_type:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        plan_kind, max_members = TypeMembershipsService._plan_fields(data, membership_type)
        price = TypeMembershipsService._price_field(data, membership_type)

        if "name" in data and data["name"] is not None:
            membership_type.name = str(data["name"]).strip()
        if "description" in data:
            membership_type.description = data["description"]
        membership_type.plan_kind = plan_kind
        membership_type.max_members = max_members
        membership_type.price = price

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el tipo de membresia: name debe ser unico")

        return membership_type

    @staticmethod
    def delete_type(id_type):
        membership_type = TypeMembership.query.get(id_type)
        if not membership_type:
            return None

        db.session.delete(membership_type)
        db.session.commit()
        return True

    @staticmethod
    def list_types():
        return TypeMembership.query.order_by(TypeMembership.id_type.asc()).all()
