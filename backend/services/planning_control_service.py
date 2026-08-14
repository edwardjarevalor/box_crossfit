from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.block_types import BlockType
from backend.models.complementary_exercises import ComplementaryExercise
from backend.models.exercise_categories import ExerciseCategory
from backend.models.exercises import Exercise
from backend.models.movement_pattern import MovementPattern
from backend.models.planning_control import PlanningControl
from backend.models.progression_levels import ProgressionLevel
from backend.models.status_planning import StatusPlanning
from backend.models.strength_exercises import StrengthExercise
from backend.models.skill_exercises import SkillExercise
from backend.models.warmup_exercises import WarmupExercise
from backend.models.wod_exercises import WodExercise


class PlanningControlService:

    @staticmethod
    def _parse_optional_int(value, field_name):
        if value in (None, ""):
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field_name} debe ser entero")

    @staticmethod
    def _get_block_type_name(id_block_type):
        block_type = BlockType.query.get(id_block_type)
        if not block_type:
            raise ValueError("id_block_type no existe")
        return (block_type.name or "").strip().lower()

    @staticmethod
    def _get_exercise_ids_for_reference(block_type_name, id_block_reference):
        if block_type_name == "warmup":
            links = WarmupExercise.query.filter_by(id_warmup=id_block_reference).all()
        elif block_type_name == "strength":
            links = StrengthExercise.query.filter_by(id_strength=id_block_reference).all()
        elif block_type_name == "skill":
            links = SkillExercise.query.filter_by(id_skill=id_block_reference).all()
        elif block_type_name == "complementary":
            links = ComplementaryExercise.query.filter_by(id_complementary=id_block_reference).all()
        elif block_type_name == "wod":
            links = WodExercise.query.filter_by(id_wod=id_block_reference).all()
        else:
            raise ValueError("Tipo de bloque no soportado para validacion")

        return [link.id_exercise for link in links]

    @staticmethod
    def _validate_progression_bounds(min_progression_id, max_progression_id):
        if min_progression_id and not ProgressionLevel.query.get(min_progression_id):
            raise ValueError("min_progression_id no existe")
        if max_progression_id and not ProgressionLevel.query.get(max_progression_id):
            raise ValueError("max_progression_id no existe")
        if min_progression_id and max_progression_id and min_progression_id > max_progression_id:
            raise ValueError("min_progression_id no puede ser mayor que max_progression_id")

    @staticmethod
    def _validate_rules_for_item(item):
        if item.expected_pattern_id and not MovementPattern.query.get(item.expected_pattern_id):
            raise ValueError("expected_pattern_id no existe")
        if item.expected_category_id and not ExerciseCategory.query.get(item.expected_category_id):
            raise ValueError("expected_category_id no existe")

        PlanningControlService._validate_progression_bounds(
            item.min_progression_id,
            item.max_progression_id,
        )

        if item.max_exercises is not None and item.max_exercises <= 0:
            raise ValueError("max_exercises debe ser mayor que 0")

        block_type_name = PlanningControlService._get_block_type_name(item.id_block_type)
        exercise_ids = PlanningControlService._get_exercise_ids_for_reference(
            block_type_name,
            item.id_block_reference,
        )

        issues = []

        if item.max_exercises is not None and len(exercise_ids) > item.max_exercises:
            issues.append(
                f"El bloque excede max_exercises={item.max_exercises} (actual={len(exercise_ids)})"
            )

        if not exercise_ids:
            issues.append("El bloque no tiene ejercicios asociados")
            return {
                "valid": False,
                "block_type": block_type_name,
                "exercise_count": 0,
                "issues": issues,
            }

        exercises = Exercise.query.filter(Exercise.id_exercise.in_(exercise_ids)).all()
        by_id = {exercise.id_exercise: exercise for exercise in exercises}

        missing_exercises = [eid for eid in exercise_ids if eid not in by_id]
        if missing_exercises:
            issues.append(f"Ejercicios inexistentes en referencias: {missing_exercises}")

        for exercise_id in exercise_ids:
            exercise = by_id.get(exercise_id)
            if not exercise:
                continue

            if item.expected_pattern_id and exercise.id_pattern != item.expected_pattern_id:
                issues.append(
                    f"Ejercicio {exercise.id_exercise} rompe patron esperado {item.expected_pattern_id}"
                )

            if item.expected_category_id and exercise.id_category != item.expected_category_id:
                issues.append(
                    f"Ejercicio {exercise.id_exercise} rompe categoria esperada {item.expected_category_id}"
                )

            if item.min_progression_id and exercise.id_progression < item.min_progression_id:
                issues.append(
                    f"Ejercicio {exercise.id_exercise} por debajo de min_progression_id={item.min_progression_id}"
                )

            if item.max_progression_id and exercise.id_progression > item.max_progression_id:
                issues.append(
                    f"Ejercicio {exercise.id_exercise} supera max_progression_id={item.max_progression_id}"
                )

        return {
            "valid": len(issues) == 0,
            "block_type": block_type_name,
            "exercise_count": len(exercise_ids),
            "issues": issues,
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
    def _default_block_type_id():
        item = (
            BlockType.query.filter(BlockType.name.in_(["WOD", "Warmup", "Strength", "Skill", "Complementary"]))
            .order_by(BlockType.id_block_type.asc())
            .first()
        )
        if not item:
            item = BlockType.query.order_by(BlockType.id_block_type.asc()).first()
        return item.id_block_type if item else None

    @staticmethod
    def _default_status_planning_id():
        item = (
            StatusPlanning.query.filter(StatusPlanning.name.in_(["Pending", "Approved", "Published"]))
            .order_by(StatusPlanning.id_status_planning.asc())
            .first()
        )
        if not item:
            item = StatusPlanning.query.order_by(StatusPlanning.id_status_planning.asc()).first()
        return item.id_status_planning if item else None

    @staticmethod
    def create_planning_item(data):
        if not data:
            raise ValueError("Se requiere un JSON con datos de planning control")

        required_fields = ["date", "id_block_reference"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        block_type_id = data.get("id_block_type")
        if block_type_id in (None, ""):
            block_type_id = PlanningControlService._default_block_type_id()

        status_planning_id = data.get("id_status_planning")
        if status_planning_id in (None, ""):
            status_planning_id = PlanningControlService._default_status_planning_id()

        if not block_type_id:
            raise ValueError("No existe block_type para asignar")
        if not status_planning_id:
            raise ValueError("No existe status_planning para asignar")

        item = PlanningControl(
            date=PlanningControlService._parse_date(data.get("date")),
            id_block_type=block_type_id,
            id_status_planning=status_planning_id,
            id_block_reference=data.get("id_block_reference"),
            notes=data.get("notes"),
            expected_pattern_id=PlanningControlService._parse_optional_int(
                data.get("expected_pattern_id"),
                "expected_pattern_id",
            ),
            expected_category_id=PlanningControlService._parse_optional_int(
                data.get("expected_category_id"),
                "expected_category_id",
            ),
            min_progression_id=PlanningControlService._parse_optional_int(
                data.get("min_progression_id"),
                "min_progression_id",
            ),
            max_progression_id=PlanningControlService._parse_optional_int(
                data.get("max_progression_id"),
                "max_progression_id",
            ),
            max_exercises=PlanningControlService._parse_optional_int(
                data.get("max_exercises"),
                "max_exercises",
            ),
        )

        validation_result = PlanningControlService._validate_rules_for_item(item)
        if not validation_result["valid"]:
            raise ValueError(
                "Reglas de planning invalidas: " + "; ".join(validation_result["issues"])
            )

        db.session.add(item)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el planning control")

        return item

    @staticmethod
    def get_planning_item(id_planning):
        return PlanningControl.query.get(id_planning)

    @staticmethod
    def update_planning_item(id_planning, data):
        item = PlanningControl.query.get(id_planning)
        if not item:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        if "date" in data:
            item.date = PlanningControlService._parse_date(data.get("date"))

        for field in ("id_block_type", "id_status_planning", "id_block_reference", "notes"):
            if field in data:
                setattr(item, field, data[field])

        for field in (
            "expected_pattern_id",
            "expected_category_id",
            "min_progression_id",
            "max_progression_id",
            "max_exercises",
        ):
            if field in data:
                setattr(
                    item,
                    field,
                    PlanningControlService._parse_optional_int(data.get(field), field),
                )

        validation_result = PlanningControlService._validate_rules_for_item(item)
        if not validation_result["valid"]:
            raise ValueError(
                "Reglas de planning invalidas: " + "; ".join(validation_result["issues"])
            )

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el planning control")

        return item

    @staticmethod
    def delete_planning_item(id_planning):
        item = PlanningControl.query.get(id_planning)
        if not item:
            return None

        db.session.delete(item)
        db.session.commit()
        return True

    @staticmethod
    def list_planning_items(date_from=None, date_to=None):
        query = PlanningControl.query

        if date_from not in (None, ""):
            query = query.filter(PlanningControl.date >= PlanningControlService._parse_date(date_from))
        if date_to not in (None, ""):
            query = query.filter(PlanningControl.date <= PlanningControlService._parse_date(date_to))

        return query.order_by(PlanningControl.date.asc(), PlanningControl.id_planning.asc()).all()

    @staticmethod
    def validate_planning_item(id_planning):
        item = PlanningControl.query.get(id_planning)
        if not item:
            return None

        return PlanningControlService._validate_rules_for_item(item)
