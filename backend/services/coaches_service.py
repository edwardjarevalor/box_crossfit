from datetime import date

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.blood import Blood
from backend.models.coaches import Coach
from backend.models.status_coaches import StatusCoach


class CoachesService:

    @staticmethod
    def _normalize_data(data):
        normalized = dict(data)
        birthdate_value = normalized.get("birthdate")

        if isinstance(birthdate_value, str) and not birthdate_value.strip():
            normalized["birthdate"] = None
        elif isinstance(birthdate_value, str):
            try:
                normalized["birthdate"] = date.fromisoformat(birthdate_value)
            except ValueError as error:
                raise ValueError("La fecha de nacimiento debe tener formato YYYY-MM-DD") from error

        return normalized

    @staticmethod
    def create_coach(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos del coach")

        required_fields = ["id_status", "first_name", "last_name", "cedula", "email"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        payload = CoachesService._normalize_data(data)
        CoachesService._validate_references(payload)
        if Coach.query.filter_by(cedula=payload["cedula"]).first():
            raise ValueError("Ya existe un coach registrado con esa cédula")
        if Coach.query.filter_by(email=payload["email"]).first():
            raise ValueError("Ya existe un coach registrado con ese email")
        if actor is not None:
            payload["id_box"] = actor.id_box
        coach = Coach(**payload)

        db.session.add(coach)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el coach: valida email único y referencias de catálogos")

        return coach

    @staticmethod
    def get_coach(id_coach, actor=None):
        coach = Coach.query.get(id_coach)
        if not coach:
            return None
        if actor is not None and coach.id_box != actor.id_box:
            return None
        return coach

    @staticmethod
    def update_coach(id_coach, data, actor=None):
        coach = Coach.query.get(id_coach)
        if not coach:
            return None
        if actor is not None and coach.id_box != actor.id_box:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        payload = CoachesService._normalize_data(data)
        payload.pop("id_box", None)
        CoachesService._validate_references(payload)
        cedula = payload.get("cedula")
        if cedula and Coach.query.filter(Coach.cedula == cedula, Coach.id_coach != id_coach).first():
            raise ValueError("Ya existe un coach registrado con esa cédula")
        email = payload.get("email")
        if email and Coach.query.filter(Coach.email == email, Coach.id_coach != id_coach).first():
            raise ValueError("Ya existe un coach registrado con ese email")
        for key, value in payload.items():
            setattr(coach, key, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el coach: valida email único y referencias de catálogos")

        return coach

    @staticmethod
    def delete_coach(id_coach, actor=None):
        coach = Coach.query.get(id_coach)
        if not coach:
            return None
        if actor is not None and coach.id_box != actor.id_box:
            return None

        db.session.delete(coach)
        db.session.commit()
        return True

    @staticmethod
    def list_coaches(actor=None):
        if actor is None:
            return Coach.query.all()
        return Coach.query.filter_by(id_box=actor.id_box).all()

    @staticmethod
    def _validate_references(payload):
        id_status = payload.get("id_status")
        if id_status is not None and not StatusCoach.query.get(id_status):
            raise ValueError("El estatus de coach seleccionado no existe")

        id_blood = payload.get("id_blood")
        if id_blood is not None and not Blood.query.get(id_blood):
            raise ValueError("El tipo de sangre seleccionado no existe")
