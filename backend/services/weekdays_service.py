from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.weekdays import Weekday


class WeekdaysService:

    @staticmethod
    def create_weekday(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del dia")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        weekday = Weekday(name=name)
        db.session.add(weekday)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el dia: name debe ser unico")

        return weekday

    @staticmethod
    def get_weekday(id_weekday):
        return Weekday.query.get(id_weekday)

    @staticmethod
    def update_weekday(id_weekday, data):
        weekday = Weekday.query.get(id_weekday)
        if not weekday:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            weekday.name = str(data["name"]).strip()

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el dia: name debe ser unico")

        return weekday

    @staticmethod
    def delete_weekday(id_weekday):
        weekday = Weekday.query.get(id_weekday)
        if not weekday:
            return None

        db.session.delete(weekday)
        db.session.commit()
        return True

    @staticmethod
    def list_weekdays():
        return Weekday.query.order_by(Weekday.id_weekday.asc()).all()
