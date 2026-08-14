from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.notifications_config import NotificationsConfig


class NotificationsConfigService:

    @staticmethod
    def create_config(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de configuracion")

        required_fields = ["id_box", "frequency_hours"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        frequency_hours = int(data.get("frequency_hours"))
        if frequency_hours <= 0:
            raise ValueError("frequency_hours debe ser mayor que 0")

        item = NotificationsConfig(
            id_box=data.get("id_box"),
            frequency_hours=frequency_hours,
            enabled=bool(data.get("enabled", True)),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear configuracion: valida box")

        return item

    @staticmethod
    def get_config(id_config):
        return NotificationsConfig.query.get(id_config)

    @staticmethod
    def update_config(id_config, data):
        item = NotificationsConfig.query.get(id_config)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "id_box" in data:
            item.id_box = data["id_box"]

        if "frequency_hours" in data:
            frequency_hours = int(data.get("frequency_hours"))
            if frequency_hours <= 0:
                raise ValueError("frequency_hours debe ser mayor que 0")
            item.frequency_hours = frequency_hours

        if "enabled" in data:
            item.enabled = bool(data.get("enabled"))

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar configuracion")

        return item

    @staticmethod
    def delete_config(id_config):
        item = NotificationsConfig.query.get(id_config)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_configs(id_box=None):
        query = NotificationsConfig.query
        if id_box is not None:
            query = query.filter_by(id_box=id_box)

        return query.order_by(NotificationsConfig.id_config.asc()).all()
