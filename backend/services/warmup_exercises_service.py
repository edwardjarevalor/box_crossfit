from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.warmup_exercises import WarmupExercise
from backend.utils.prescription_utils import build_prescription


class WarmupExercisesService:

    @staticmethod
    def create_warmup_exercise(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del ejercicio de warmup")

        required_fields = ["id_warmup", "id_exercise"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        reps = data.get("reps")
        rounds = data.get("rounds")
        time = data.get("time")
        distance = data.get("distance")
        weight = data.get("weight")

        if not any([reps, rounds, time, distance, weight, data.get("prescription")]):
            raise ValueError("Indica reps, rounds, tiempo, distancia, peso o una prescripción")

        prescription = build_prescription(
            reps=reps,
            rounds=rounds,
            time=time,
            distance=distance,
            weight=weight,
            fallback=data.get("prescription"),
        )

        item = WarmupExercise(
            id_warmup=data.get("id_warmup"),
            id_exercise=data.get("id_exercise"),
            prescription=prescription,
            reps=reps,
            rounds=rounds,
            time=time,
            distance=distance,
            weight=weight,
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el ejercicio de warmup: valida warmup y ejercicio")

        return item

    @staticmethod
    def get_warmup_exercise(id_warmup_exercise):
        return WarmupExercise.query.get(id_warmup_exercise)

    @staticmethod
    def update_warmup_exercise(id_warmup_exercise, data):
        item = WarmupExercise.query.get(id_warmup_exercise)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_warmup", "id_exercise"):
            if field in data:
                setattr(item, field, data[field])

        for field in ("reps", "rounds", "time", "distance", "weight"):
            if field in data:
                setattr(item, field, data[field])

        if "prescription" in data and data["prescription"] is not None:
            item.prescription = str(data["prescription"]).strip()
        elif any(field in data for field in ("reps", "rounds", "time", "distance", "weight")):
            item.prescription = build_prescription(
                reps=item.reps,
                rounds=item.rounds,
                time=item.time,
                distance=item.distance,
                weight=item.weight,
                fallback=item.prescription,
            )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el ejercicio de warmup")

        return item

    @staticmethod
    def delete_warmup_exercise(id_warmup_exercise):
        item = WarmupExercise.query.get(id_warmup_exercise)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_warmup_exercises(id_warmup=None):
        query = WarmupExercise.query
        if id_warmup is not None:
            query = query.filter_by(id_warmup=id_warmup)

        return query.order_by(WarmupExercise.id_warmup_exercise.asc()).all()
