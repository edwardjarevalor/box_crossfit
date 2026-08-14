from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.blood import Blood


class BloodService:

    @staticmethod
    def create_blood(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del tipo de sangre")

        description_blood = (data.get("description_blood") or "").strip()
        if not description_blood:
            raise ValueError("description_blood es requerido")

        blood = Blood(description_blood=description_blood)
        db.session.add(blood)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el tipo de sangre")

        return blood

    @staticmethod
    def get_blood(id_blood):
        return Blood.query.get(id_blood)

    @staticmethod
    def update_blood(id_blood, data):
        blood = Blood.query.get(id_blood)
        if not blood:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "description_blood" in data and data["description_blood"] is not None:
            blood.description_blood = str(data["description_blood"]).strip()

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el tipo de sangre")

        return blood

    @staticmethod
    def delete_blood(id_blood):
        blood = Blood.query.get(id_blood)
        if not blood:
            return None

        db.session.delete(blood)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se puede eliminar: hay atletas o coaches usando este tipo de sangre")

        return True

    @staticmethod
    def list_blood():
        return Blood.query.order_by(Blood.id_blood.asc()).all()
