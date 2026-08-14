from datetime import date

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.body_measurements import BodyMeasurement
from backend.models.medical_conditions import MedicalCondition
from backend.models.medical_evaluations import MedicalEvaluation
from backend.models.memberships import Membership
from backend.models.personal_records import PersonalRecord
from backend.models.status_athletes import StatusAthlete
from backend.models.status_memberships import StatusMembership
from backend.models.type_memberships import TypeMembership
from backend.services.athlete_status_service import recalculate_statuses_for_box
from backend.utils.uploads import save_image_upload


class AthletesService:

    @staticmethod
    def recalculate_statuses(actor=None):
        id_box = actor.id_box if actor is not None else None
        return recalculate_statuses_for_box(id_box=id_box)

    @staticmethod
    def save_photo(file_storage):
        return save_image_upload(file_storage, "athletes")

    @staticmethod
    def _validate_status(payload):
        if "id_status" not in payload or payload["id_status"] is None:
            return
        if not StatusAthlete.query.get(payload["id_status"]):
            raise ValueError("id_status invalido: debe ser un estatus de atleta existente (Active/Suspended/Inactive)")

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
    def create_athlete(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos del atleta")

        required_fields = [
            "id_status", "first_name", "last_name", "cedula", "email",
            "id_membership_type", "membership_start_date", "membership_end_date",
        ]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        payload = AthletesService._normalize_data(data)
        membership_type_id = payload.pop("id_membership_type")
        membership_start_date = AthletesService._parse_membership_date(
            payload.pop("membership_start_date"), "membership_start_date"
        )
        membership_end_date = AthletesService._parse_membership_date(
            payload.pop("membership_end_date"), "membership_end_date"
        )
        if membership_end_date < membership_start_date:
            raise ValueError("membership_end_date debe ser mayor o igual que membership_start_date")
        if not TypeMembership.query.get(membership_type_id):
            raise ValueError("El tipo de membresía seleccionado no existe")
        membership_status = StatusMembership.query.filter(
            StatusMembership.name.in_(["Activa", "Active", "Activo"])
        ).order_by(StatusMembership.id_status_membership.asc()).first()
        if not membership_status:
            raise ValueError("No existe un estatus activo para la membresía")
        AthletesService._validate_status(payload)
        if Athlete.query.filter_by(cedula=payload["cedula"]).first():
            raise ValueError("Ya existe un atleta registrado con esa cédula")
        if actor is not None:
            payload["id_box"] = actor.id_box
        athlete = Athlete(**payload)

        db.session.add(athlete)
        try:
            db.session.flush()
            membership = Membership(
                id_type=membership_type_id,
                id_status=membership_status.id_status_membership,
                id_athlete=athlete.id_athlete,
                start_date=membership_start_date,
                end_date=membership_end_date,
            )
            membership.members = [athlete]
            db.session.add(membership)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el atleta: valida email único y referencias de catálogos")

        return athlete

    @staticmethod
    def _parse_membership_date(value, field_name):
        try:
            return date.fromisoformat(str(value))
        except (TypeError, ValueError) as error:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD") from error

    @staticmethod
    def get_athlete(id_athlete, actor=None):
        athlete = Athlete.query.get(id_athlete)
        if not athlete:
            return None
        if actor is not None and athlete.id_box != actor.id_box:
            return None
        return athlete

    @staticmethod
    def update_athlete(id_athlete, data, actor=None):
        athlete = Athlete.query.get(id_athlete)
        if not athlete:
            return None
        if actor is not None and athlete.id_box != actor.id_box:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        payload = AthletesService._normalize_data(data)
        AthletesService._validate_status(payload)
        payload.pop("id_box", None)
        cedula = payload.get("cedula")
        if cedula and Athlete.query.filter(Athlete.cedula == cedula, Athlete.id_athlete != id_athlete).first():
            raise ValueError("Ya existe un atleta registrado con esa cédula")
        for key, value in payload.items():
            setattr(athlete, key, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el atleta: valida email único y referencias de catálogos")

        return athlete

    @staticmethod
    def delete_athlete(id_athlete, actor=None):
        athlete = Athlete.query.get(id_athlete)
        if not athlete:
            return None
        if actor is not None and athlete.id_box != actor.id_box:
            return None

        # Trazabilidad: si el atleta ya tiene historial clinico/deportivo, no se elimina
        # fisicamente (rompería FKs); se debe cambiar su estatus en su lugar.
        has_history = (
            MedicalCondition.query.filter_by(id_athlete=id_athlete).first() is not None
            or MedicalEvaluation.query.filter_by(id_athlete=id_athlete).first() is not None
            or BodyMeasurement.query.filter_by(id_athlete=id_athlete).first() is not None
            or PersonalRecord.query.filter_by(id_athlete=id_athlete).first() is not None
        )
        if has_history:
            raise ValueError(
                "No se puede eliminar: el atleta tiene historial médico o deportivo. Usa cambiar estatus en su lugar."
            )

        db.session.delete(athlete)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se puede eliminar: el atleta tiene registros relacionados")

        return True

    @staticmethod
    def list_athletes(actor=None):
        if actor is None:
            return Athlete.query.all()
        return Athlete.query.filter_by(id_box=actor.id_box).all()
