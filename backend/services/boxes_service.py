from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.boxes import Box


class BoxesService:

    @staticmethod
    def create_box(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del box")

        required_fields = ["name"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        box = Box(**data)

        db.session.add(box)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el box: valida referencias de catálogos")

        return box

    @staticmethod
    def get_box(id_box):
        return Box.query.get(id_box)

    @staticmethod
    def update_box(id_box, data):
        box = Box.query.get(id_box)
        if not box:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for key, value in data.items():
            setattr(box, key, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el box: valida referencias de catálogos")

        return box

    @staticmethod
    def delete_box(id_box):
        box = Box.query.get(id_box)
        if not box:
            return None

        db.session.delete(box)
        db.session.commit()
        return True

    @staticmethod
    def list_boxes():
        return Box.query.all()
