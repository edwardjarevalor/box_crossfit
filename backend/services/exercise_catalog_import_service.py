from sqlalchemy import func

from backend.app.extensions import db
from backend.data.exercise_catalog_seed import CATALOG, WOD_TYPES, DEFAULT_PROGRESSION_LEVEL
from backend.models.exercise_categories import ExerciseCategory
from backend.models.exercise_types import ExerciseType
from backend.models.movement_pattern import MovementPattern
from backend.models.progression_levels import ProgressionLevel
from backend.models.exercises import Exercise
from backend.models.wod_types import WodType


class ExerciseCatalogImportService:
    """Siembra el catálogo base de ejercicios y tipos de WOD del box."""

    @staticmethod
    def _get_or_create(model, name, description=None):
        existing = model.query.filter(func.lower(model.name) == name.strip().lower()).first()
        if existing:
            return existing, False

        item = model(name=name.strip(), description=description)
        db.session.add(item)
        db.session.flush()
        return item, True

    @staticmethod
    def import_catalog():
        summary = {
            "categories_created": 0,
            "types_created": 0,
            "patterns_created": 0,
            "progression_created": 0,
            "wod_types_created": 0,
            "exercises_created": 0,
            "exercises_skipped": 0,
        }

        try:
            progression, created = ExerciseCatalogImportService._get_or_create(
                ProgressionLevel,
                DEFAULT_PROGRESSION_LEVEL,
                description="Nivel general asignado durante la importación del catálogo.",
            )
            if created:
                summary["progression_created"] += 1

            for wod_type_name in WOD_TYPES:
                _, created = ExerciseCatalogImportService._get_or_create(WodType, wod_type_name)
                if created:
                    summary["wod_types_created"] += 1

            existing_exercise_names = {
                name.lower() for (name,) in db.session.query(Exercise.name).all()
            }

            for category_data in CATALOG:
                category, created = ExerciseCatalogImportService._get_or_create(
                    ExerciseCategory, category_data["name"], description=category_data.get("description")
                )
                if created:
                    summary["categories_created"] += 1

                exercise_type, created = ExerciseCatalogImportService._get_or_create(
                    ExerciseType, category_data["name"], description=category_data.get("description")
                )
                if created:
                    summary["types_created"] += 1

                for pattern_name, exercise_names in category_data["patterns"].items():
                    pattern, created = ExerciseCatalogImportService._get_or_create(MovementPattern, pattern_name)
                    if created:
                        summary["patterns_created"] += 1

                    for exercise_name in exercise_names:
                        key = exercise_name.strip().lower()
                        if key in existing_exercise_names:
                            summary["exercises_skipped"] += 1
                            continue

                        existing_exercise_names.add(key)
                        db.session.add(
                            Exercise(
                                name=exercise_name.strip(),
                                id_category=category.id_category,
                                id_type=exercise_type.id_type,
                                id_pattern=pattern.id_pattern,
                                id_progression=progression.id_progression,
                            )
                        )
                        summary["exercises_created"] += 1

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return summary
