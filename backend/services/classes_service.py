from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.classes import Class
from backend.models.schedules import Schedule


class ClassesService:

    @staticmethod
    def create_class(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la clase")

        required_fields = ["name", "capacity"]
        if actor is None:
            required_fields.append("id_box")
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        payload = dict(data)
        if actor is not None:
            payload["id_box"] = actor.id_box

        new_class = Class(**payload)
        db.session.add(new_class)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la clase: valida coach, box y catalogos")

        return new_class

    @staticmethod
    def get_class(id_class, actor=None):
        item = Class.query.get(id_class)
        if actor is not None and item and item.id_box != actor.id_box:
            return None
        return item

    @staticmethod
    def update_class(id_class, data, actor=None):
        item = ClassesService.get_class(id_class, actor=actor)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        payload = dict(data)
        payload.pop("id_box", None)

        for key, value in payload.items():
            setattr(item, key, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la clase: valida coach, box y catalogos")

        return item

    @staticmethod
    def delete_class(id_class, actor=None):
        item = ClassesService.get_class(id_class, actor=actor)
        if not item:
            return None

        Schedule.query.filter_by(id_class=id_class).delete()
        db.session.delete(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se puede eliminar la clase porque tiene registros relacionados")
        return True

    @staticmethod
    def list_classes(actor=None):
        query = Class.query.order_by(Class.id_class.asc())
        if actor is not None:
            query = query.filter_by(id_box=actor.id_box)
        return query.all()
