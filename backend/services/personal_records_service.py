from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.personal_records import PersonalRecord


class PersonalRecordsService:

    @staticmethod
    def _parse_date(value):
        if value in (None, ""):
            raise ValueError("date es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("date debe tener formato YYYY-MM-DD")

    @staticmethod
    def create_personal_record(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del PR")

        required_fields = ["id_athlete", "id_exercise", "id_pr_type", "value", "date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        item = PersonalRecord(
            id_athlete=data.get("id_athlete"),
            id_exercise=data.get("id_exercise"),
            id_pr_type=data.get("id_pr_type"),
            value=str(data.get("value")).strip(),
            date=PersonalRecordsService._parse_date(data.get("date")),
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el PR: valida atleta, ejercicio y tipo")

        return item

    @staticmethod
    def get_personal_record(id_pr):
        return PersonalRecord.query.get(id_pr)

    @staticmethod
    def update_personal_record(id_pr, data):
        item = PersonalRecord.query.get(id_pr)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_athlete", "id_exercise", "id_pr_type"):
            if field in data:
                setattr(item, field, data[field])

        if "value" in data and data["value"] is not None:
            item.value = str(data["value"]).strip()

        if "date" in data:
            item.date = PersonalRecordsService._parse_date(data.get("date"))

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el PR")

        return item

    @staticmethod
    def delete_personal_record(id_pr):
        item = PersonalRecord.query.get(id_pr)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_personal_records(id_athlete=None, id_exercise=None, id_pr_type=None, date_from=None, date_to=None):
        query = PersonalRecord.query

        if id_athlete is not None:
            query = query.filter_by(id_athlete=id_athlete)
        if id_exercise is not None:
            query = query.filter_by(id_exercise=id_exercise)
        if id_pr_type is not None:
            query = query.filter_by(id_pr_type=id_pr_type)
        if date_from not in (None, ""):
            query = query.filter(PersonalRecord.date >= PersonalRecordsService._parse_date(date_from))
        if date_to not in (None, ""):
            query = query.filter(PersonalRecord.date <= PersonalRecordsService._parse_date(date_to))

        return query.order_by(PersonalRecord.date.desc(), PersonalRecord.id_pr.desc()).all()
