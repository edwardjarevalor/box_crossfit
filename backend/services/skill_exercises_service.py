from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.skill_exercises import SkillExercise
from backend.utils.prescription_utils import build_prescription


class SkillExercisesService:

    @staticmethod
    def create_skill_exercise(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del ejercicio de habilidad")

        required_fields = ["id_skill", "id_exercise"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        reps = data.get("reps")
        rounds = data.get("rounds")
        time = data.get("time")
        weight = data.get("weight")

        if not any([reps, rounds, time, weight, data.get("prescription")]):
            raise ValueError("Indica reps, rounds, tiempo, peso o una prescripción")

        prescription = build_prescription(
            reps=reps,
            rounds=rounds,
            time=time,
            weight=weight,
            fallback=data.get("prescription"),
        )

        item = SkillExercise(
            id_skill=data.get("id_skill"),
            id_exercise=data.get("id_exercise"),
            prescription=prescription,
            reps=reps,
            rounds=rounds,
            time=time,
            weight=weight,
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el ejercicio de habilidad: valida el bloque y el ejercicio")

        return item

    @staticmethod
    def get_skill_exercise(id_skill_exercise):
        return SkillExercise.query.get(id_skill_exercise)

    @staticmethod
    def update_skill_exercise(id_skill_exercise, data):
        item = SkillExercise.query.get(id_skill_exercise)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_skill", "id_exercise"):
            if field in data:
                setattr(item, field, data[field])

        for field in ("reps", "rounds", "time", "weight"):
            if field in data:
                setattr(item, field, data[field])

        if "prescription" in data and data["prescription"] is not None:
            item.prescription = str(data["prescription"]).strip()
        elif any(field in data for field in ("reps", "rounds", "time", "weight")):
            item.prescription = build_prescription(
                reps=item.reps,
                rounds=item.rounds,
                time=item.time,
                weight=item.weight,
                fallback=item.prescription,
            )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el ejercicio de habilidad")

        return item

    @staticmethod
    def delete_skill_exercise(id_skill_exercise):
        item = SkillExercise.query.get(id_skill_exercise)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_skill_exercises(id_skill=None):
        query = SkillExercise.query
        if id_skill is not None:
            query = query.filter_by(id_skill=id_skill)

        return query.order_by(SkillExercise.id_skill_exercise.asc()).all()
