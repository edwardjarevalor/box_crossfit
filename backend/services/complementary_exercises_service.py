from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.complementary_exercises import ComplementaryExercise
from backend.utils.prescription_utils import build_prescription


class ComplementaryExercisesService:

    @staticmethod
    def create_complementary_exercise(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del ejercicio complementario")

        required_fields = ["id_complementary", "id_exercise"]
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

        item = ComplementaryExercise(
            id_complementary=data.get("id_complementary"),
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
            raise ValueError("No se pudo crear el ejercicio complementario: valida el bloque y el ejercicio")

        return item

    @staticmethod
    def get_complementary_exercise(id_complementary_exercise):
        return ComplementaryExercise.query.get(id_complementary_exercise)

    @staticmethod
    def update_complementary_exercise(id_complementary_exercise, data):
        item = ComplementaryExercise.query.get(id_complementary_exercise)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_complementary", "id_exercise"):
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
            raise ValueError("No se pudo actualizar el ejercicio complementario")

        return item

    @staticmethod
    def delete_complementary_exercise(id_complementary_exercise):
        item = ComplementaryExercise.query.get(id_complementary_exercise)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_complementary_exercises(id_complementary=None):
        query = ComplementaryExercise.query
        if id_complementary is not None:
            query = query.filter_by(id_complementary=id_complementary)

        return query.order_by(ComplementaryExercise.id_complementary_exercise.asc()).all()
