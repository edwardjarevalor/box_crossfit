from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.class_sessions import ClassSession
from backend.models.cooldown_exercises import CooldownExercise
from backend.models.complementary_exercises import ComplementaryExercise
from backend.models.schedules import Schedule
from backend.models.skill_exercises import SkillExercise
from backend.models.strength_exercises import StrengthExercise
from backend.models.warmups import Warmup
from backend.models.warmup_exercises import WarmupExercise
from backend.models.wod_exercises import WodExercise


class ClassSessionsService:

    BLOCK_FIELDS = (
        "id_warmup",
        "id_strength",
        "id_skill",
        "id_wod",
        "id_complementary",
        "id_cooldown",
    )

    BLOCK_EXERCISE_RULES = {
        "id_warmup": (WarmupExercise, "id_warmup", "Warm-Up"),
        "id_strength": (StrengthExercise, "id_strength", "Strength"),
        "id_skill": (SkillExercise, "id_skill", "Skill"),
        "id_wod": (WodExercise, "id_wod", "WOD"),
        "id_complementary": (ComplementaryExercise, "id_complementary", "Complementario"),
        "id_cooldown": (CooldownExercise, "id_cooldown", "Cool Down"),
    }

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
    def _has_training_block(item):
        return any(getattr(item, field) for field in ClassSessionsService.BLOCK_FIELDS)

    @staticmethod
    def _validate_blocks_have_exercises(item):
        missing_exercises = []
        for field, (model, model_fk_field, label) in ClassSessionsService.BLOCK_EXERCISE_RULES.items():
            block_id = getattr(item, field)
            if not block_id:
                continue
            exists_exercise = model.query.filter(getattr(model, model_fk_field) == block_id).first()
            if not exists_exercise:
                missing_exercises.append(label)

        if missing_exercises:
            labels = ", ".join(missing_exercises)
            raise ValueError(
                f"Los bloques seleccionados deben tener ejercicios cargados previamente: {labels}"
            )

    @staticmethod
    def _clone_warmup_with_exercises(source_warmup_id):
        source = Warmup.query.get(source_warmup_id)
        if not source:
            raise ValueError("El bloque de Warm-Up seleccionado no existe")

        cloned = Warmup(
            name=source.name,
            id_status=source.id_status,
            description=source.description,
        )
        db.session.add(cloned)
        db.session.flush()

        source_exercises = WarmupExercise.query.filter_by(id_warmup=source_warmup_id).all()
        for exercise in source_exercises:
            db.session.add(
                WarmupExercise(
                    id_warmup=cloned.id_warmup,
                    id_exercise=exercise.id_exercise,
                    prescription=exercise.prescription,
                    reps=exercise.reps,
                    rounds=exercise.rounds,
                    time=exercise.time,
                    distance=exercise.distance,
                    weight=exercise.weight,
                )
            )

        return cloned.id_warmup

    @staticmethod
    def _ensure_session_specific_warmup(warmup_id, current_session_id=None):
        if not warmup_id:
            return None

        query = ClassSession.query.filter(ClassSession.id_warmup == warmup_id)
        if current_session_id is not None:
            query = query.filter(ClassSession.id_class_session != current_session_id)

        if query.first() is not None:
            return ClassSessionsService._clone_warmup_with_exercises(warmup_id)

        return warmup_id

    @staticmethod
    def create_class_session(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la sesión de clase")

        id_schedule = data.get("id_schedule")
        if not id_schedule:
            raise ValueError("id_schedule es requerido")

        if not Schedule.query.get(id_schedule):
            raise ValueError("El horario indicado no existe")

        session_date = ClassSessionsService._parse_date(data.get("date"))

        item = ClassSession(
            id_schedule=id_schedule,
            date=session_date,
            notes=data.get("notes"),
        )
        for field in ClassSessionsService.BLOCK_FIELDS:
            setattr(item, field, data.get(field) or None)

        item.id_warmup = ClassSessionsService._ensure_session_specific_warmup(item.id_warmup)

        if not ClassSessionsService._has_training_block(item):
            raise ValueError("La sesión debe incluir al menos un bloque de entrenamiento")
        ClassSessionsService._validate_blocks_have_exercises(item)

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("Ya existe una sesión para ese horario en esa fecha")

        return item

    @staticmethod
    def get_class_session(id_class_session):
        return ClassSession.query.get(id_class_session)

    @staticmethod
    def update_class_session(id_class_session, data):
        item = ClassSession.query.get(id_class_session)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "id_schedule" in data and data["id_schedule"]:
            if not Schedule.query.get(data["id_schedule"]):
                raise ValueError("El horario indicado no existe")
            item.id_schedule = data["id_schedule"]

        if "date" in data:
            item.date = ClassSessionsService._parse_date(data["date"])

        if "notes" in data:
            item.notes = data["notes"]

        for field in ClassSessionsService.BLOCK_FIELDS:
            if field in data:
                item_value = data.get(field)
                setattr(item, field, item_value or None)

        item.id_warmup = ClassSessionsService._ensure_session_specific_warmup(
            item.id_warmup,
            current_session_id=item.id_class_session,
        )

        if not ClassSessionsService._has_training_block(item):
            db.session.rollback()
            raise ValueError("La sesión debe incluir al menos un bloque de entrenamiento")
        ClassSessionsService._validate_blocks_have_exercises(item)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("Ya existe una sesión para ese horario en esa fecha")

        return item

    @staticmethod
    def delete_class_session(id_class_session):
        item = ClassSession.query.get(id_class_session)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_class_sessions(id_schedule=None, date_from=None, date_to=None):
        query = ClassSession.query
        if id_schedule is not None:
            query = query.filter_by(id_schedule=id_schedule)
        if date_from is not None:
            query = query.filter(ClassSession.date >= date_from)
        if date_to is not None:
            query = query.filter(ClassSession.date <= date_to)

        return query.order_by(ClassSession.date.asc()).all()
