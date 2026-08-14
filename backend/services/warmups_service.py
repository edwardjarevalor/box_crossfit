from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.status_warmups import StatusWarmup
from backend.models.warmups import Warmup


class WarmupsService:

    @staticmethod
    def _default_status_id():
        item = (
            StatusWarmup.query.filter(StatusWarmup.name_status.in_(["Active", "Activo"]))
            .order_by(StatusWarmup.id_status.asc())
            .first()
        )
        if not item:
            item = StatusWarmup.query.order_by(StatusWarmup.id_status.asc()).first()
        return item.id_status if item else None

    @staticmethod
    def create_warmup(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del warmup")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValueError("name es requerido")

        id_status = data.get("id_status")
        if id_status in (None, ""):
            id_status = WarmupsService._default_status_id()

        item = Warmup(
            name=name,
            id_status=id_status,
            description=data.get("description"),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el warmup")

        return item

    @staticmethod
    def get_warmup(id_warmup):
        return Warmup.query.get(id_warmup)

    @staticmethod
    def update_warmup(id_warmup, data):
        item = Warmup.query.get(id_warmup)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "name" in data and data["name"] is not None:
            item.name = str(data["name"]).strip()
        if "description" in data:
            item.description = data["description"]
        if "id_status" in data:
            item.id_status = data["id_status"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el warmup")

        return item

    @staticmethod
    def delete_warmup(id_warmup):
        item = Warmup.query.get(id_warmup)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_warmups():
        return Warmup.query.order_by(Warmup.id_warmup.asc()).all()
