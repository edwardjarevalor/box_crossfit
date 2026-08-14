from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.exercises import Exercise
from backend.models.status_exercises import StatusExercise


class ExercisesService:

    @staticmethod
    def _default_status_id():
        status = (
            StatusExercise.query.filter(
                StatusExercise.description_status_exercise.in_(["Active", "Activo"])
            )
            .order_by(StatusExercise.id_status_exercise.asc())
            .first()
        )
        if not status:
            status = StatusExercise.query.order_by(StatusExercise.id_status_exercise.asc()).first()
        return status.id_status_exercise if status else None

    @staticmethod
    def create_exercise(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos del ejercicio")

        required_fields = ["name", "id_category", "id_type", "id_pattern", "id_progression"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        status_id = data.get("id_status")
        if status_id in (None, ""):
            status_id = ExercisesService._default_status_id()

        item = Exercise(
            name=(data.get("name") or "").strip(),
            description=data.get("description"),
            id_category=data.get("id_category"),
            id_type=data.get("id_type"),
            id_pattern=data.get("id_pattern"),
            id_progression=data.get("id_progression"),
            id_status=status_id,
        )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el ejercicio: valida FKs de catalogos")

        return item

    @staticmethod
    def get_exercise(id_exercise):
        return Exercise.query.get(id_exercise)

    @staticmethod
    def update_exercise(id_exercise, data):
        item = Exercise.query.get(id_exercise)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        for field in ("id_category", "id_type", "id_pattern", "id_progression", "id_status"):
            if field in data:
                setattr(item, field, data[field])

        if "name" in data and data["name"] is not None:
            item.name = str(data["name"]).strip()
        if "description" in data:
            item.description = data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el ejercicio")

        return item

    @staticmethod
    def delete_exercise(id_exercise):
        item = Exercise.query.get(id_exercise)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_exercises():
        return Exercise.query.order_by(Exercise.id_exercise.asc()).all()
