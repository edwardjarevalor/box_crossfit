from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.medical_conditions import MedicalCondition


class MedicalConditionsService:

    @staticmethod
    def _role_name(actor):
        if not actor or not actor.role:
            return ""
        return actor.role.name.strip().lower()

    @staticmethod
    def _athlete_in_scope(id_athlete, actor):
        athlete = Athlete.query.get(id_athlete)
        if not athlete:
            return None
        if actor is not None and MedicalConditionsService._role_name(actor) != "root" and athlete.id_box != actor.id_box:
            return None
        return athlete

    @staticmethod
    def create_medical_condition(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la condicion medica")

        id_athlete = data.get("id_athlete")
        id_condition = data.get("id_condition")

        if id_athlete in (None, ""):
            raise ValueError("id_athlete es requerido")
        if id_condition in (None, ""):
            raise ValueError("id_condition es requerido")

        if not MedicalConditionsService._athlete_in_scope(id_athlete, actor):
            raise ValueError("id_athlete invalido o fuera de tu box")

        medical_condition = MedicalCondition(
            id_athlete=id_athlete,
            id_condition=id_condition,
            notes=data.get("notes"),
        )

        db.session.add(medical_condition)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la condicion medica: valida FK de atleta y catalogo")

        return medical_condition

    @staticmethod
    def get_medical_condition(id_medical_condition, actor=None):
        medical_condition = MedicalCondition.query.get(id_medical_condition)
        if not medical_condition:
            return None
        if not MedicalConditionsService._athlete_in_scope(medical_condition.id_athlete, actor):
            return None
        return medical_condition

    @staticmethod
    def update_medical_condition(id_medical_condition, data, actor=None):
        medical_condition = MedicalConditionsService.get_medical_condition(id_medical_condition, actor)
        if not medical_condition:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "id_athlete" in data and data["id_athlete"] is not None:
            if not MedicalConditionsService._athlete_in_scope(data["id_athlete"], actor):
                raise ValueError("id_athlete invalido o fuera de tu box")

        for field in ("id_athlete", "id_condition", "notes"):
            if field in data:
                setattr(medical_condition, field, data[field])

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la condicion medica: valida FK de atleta y catalogo")

        return medical_condition

    @staticmethod
    def delete_medical_condition(id_medical_condition, actor=None):
        medical_condition = MedicalConditionsService.get_medical_condition(id_medical_condition, actor)
        if not medical_condition:
            return None

        db.session.delete(medical_condition)
        db.session.commit()
        return True

    @staticmethod
    def list_medical_conditions(actor=None):
        query = MedicalCondition.query.order_by(MedicalCondition.id_medical_condition.asc())

        if actor is not None and MedicalConditionsService._role_name(actor) != "root":
            query = query.join(Athlete, MedicalCondition.id_athlete == Athlete.id_athlete).filter(
                Athlete.id_box == actor.id_box
            )

        return query.all()
