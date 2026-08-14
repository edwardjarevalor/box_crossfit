from datetime import datetime

from sqlalchemy import and_
from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.audit_log_json import AuditLogJson


class AuditLogJsonService:

    @staticmethod
    def _parse_datetime(value, field_name):
        if value in (None, ""):
            return None

        if isinstance(value, datetime):
            return value

        raw = str(value).strip()
        try:
            return datetime.fromisoformat(raw)
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato ISO datetime")

    @staticmethod
    def create_audit_event(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de auditoria")

        required_fields = ["table_name", "record_id", "action_type", "changed_by", "id_box"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        changed_at = AuditLogJsonService._parse_datetime(data.get("changed_at"), "changed_at")

        item = AuditLogJson(
            table_name=str(data.get("table_name")).strip(),
            record_id=data.get("record_id"),
            action_type=str(data.get("action_type")).strip().upper(),
            changed_by=data.get("changed_by"),
            id_box=data.get("id_box"),
            json_old=data.get("json_old"),
            json_new=data.get("json_new"),
        )

        if changed_at is not None:
            item.changed_at = changed_at

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el evento de auditoria: valida usuario y box")

        return item

    @staticmethod
    def get_audit_event(id_audit):
        return AuditLogJson.query.get(id_audit)

    @staticmethod
    def list_audit_events(
        table_name=None,
        action_type=None,
        changed_by=None,
        id_box=None,
        changed_at_from=None,
        changed_at_to=None,
    ):
        query = AuditLogJson.query

        if table_name not in (None, ""):
            query = query.filter_by(table_name=str(table_name).strip())

        if action_type not in (None, ""):
            query = query.filter_by(action_type=str(action_type).strip().upper())

        if changed_by is not None:
            query = query.filter_by(changed_by=changed_by)

        if id_box is not None:
            query = query.filter_by(id_box=id_box)

        dt_from = AuditLogJsonService._parse_datetime(changed_at_from, "changed_at_from")
        dt_to = AuditLogJsonService._parse_datetime(changed_at_to, "changed_at_to")

        if dt_from is not None and dt_to is not None:
            query = query.filter(and_(AuditLogJson.changed_at >= dt_from, AuditLogJson.changed_at <= dt_to))
        elif dt_from is not None:
            query = query.filter(AuditLogJson.changed_at >= dt_from)
        elif dt_to is not None:
            query = query.filter(AuditLogJson.changed_at <= dt_to)

        return query.order_by(AuditLogJson.changed_at.desc(), AuditLogJson.id_audit.desc()).all()
