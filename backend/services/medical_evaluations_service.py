from sqlalchemy.exc import IntegrityError
from datetime import date

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.medical_evaluations import MedicalEvaluation


class MedicalEvaluationsService:

    @staticmethod
    def _parse_date(value, field_name="evaluation_date"):
        if value in (None, ""):
            return None
        if isinstance(value, date):
            return value
        try:
            return date.fromisoformat(str(value))
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD")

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
        if actor is not None and MedicalEvaluationsService._role_name(actor) != "root" and athlete.id_box != actor.id_box:
            return None
        return athlete

    @staticmethod
    def create_medical_evaluation(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la evaluacion medica")

        id_athlete = data.get("id_athlete")
        evaluator = (data.get("evaluator") or "").strip()
        evaluation_date = MedicalEvaluationsService._parse_date(data.get("evaluation_date"))

        if id_athlete in (None, ""):
            raise ValueError("id_athlete es requerido")
        if not evaluator:
            raise ValueError("evaluator es requerido")
        if evaluation_date is None:
            raise ValueError("evaluation_date es requerida")

        if not MedicalEvaluationsService._athlete_in_scope(id_athlete, actor):
            raise ValueError("id_athlete invalido o fuera de tu box")

        medical_evaluation = MedicalEvaluation(
            id_athlete=id_athlete,
            evaluation_date=evaluation_date,
            evaluator=evaluator,
            notes=data.get("notes"),
        )

        db.session.add(medical_evaluation)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la evaluacion medica: valida FK de atleta")

        return medical_evaluation

    @staticmethod
    def get_medical_evaluation(id_medical_evaluation, actor=None):
        medical_evaluation = MedicalEvaluation.query.get(id_medical_evaluation)
        if not medical_evaluation:
            return None
        if not MedicalEvaluationsService._athlete_in_scope(medical_evaluation.id_athlete, actor):
            return None
        return medical_evaluation

    @staticmethod
    def update_medical_evaluation(id_medical_evaluation, data, actor=None):
        medical_evaluation = MedicalEvaluationsService.get_medical_evaluation(id_medical_evaluation, actor)
        if not medical_evaluation:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "id_athlete" in data and data["id_athlete"] is not None:
            if not MedicalEvaluationsService._athlete_in_scope(data["id_athlete"], actor):
                raise ValueError("id_athlete invalido o fuera de tu box")
            medical_evaluation.id_athlete = data["id_athlete"]
        if "evaluator" in data and data["evaluator"] is not None:
            medical_evaluation.evaluator = str(data["evaluator"]).strip()
        if "evaluation_date" in data:
            parsed_date = MedicalEvaluationsService._parse_date(data.get("evaluation_date"))
            if parsed_date is None:
                raise ValueError("evaluation_date es requerida")
            medical_evaluation.evaluation_date = parsed_date
        if "notes" in data:
            medical_evaluation.notes = data["notes"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la evaluacion medica: valida FK de atleta")

        return medical_evaluation

    @staticmethod
    def delete_medical_evaluation(id_medical_evaluation, actor=None):
        medical_evaluation = MedicalEvaluationsService.get_medical_evaluation(id_medical_evaluation, actor)
        if not medical_evaluation:
            return None

        db.session.delete(medical_evaluation)
        db.session.commit()
        return True

    @staticmethod
    def list_medical_evaluations(actor=None):
        query = MedicalEvaluation.query.order_by(MedicalEvaluation.id_medical_evaluation.asc())

        if actor is not None and MedicalEvaluationsService._role_name(actor) != "root":
            query = query.join(Athlete, MedicalEvaluation.id_athlete == Athlete.id_athlete).filter(
                Athlete.id_box == actor.id_box
            )

        return query.all()
