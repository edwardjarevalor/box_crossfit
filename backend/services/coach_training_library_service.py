from backend.models.exercise_categories import ExerciseCategory
from backend.models.exercise_types import ExerciseType
from backend.models.exercises import Exercise
from backend.models.movement_pattern import MovementPattern
from backend.models.progression_levels import ProgressionLevel
from backend.models.user_profiles import UserProfile
from backend.models.wod_types import WodType


class CoachTrainingLibraryService:

    @staticmethod
    def _ensure_coach_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile or profile.id_coach is None:
            raise ValueError("El usuario autenticado no tiene perfil de coach")

    @staticmethod
    def library(id_user):
        CoachTrainingLibraryService._ensure_coach_user(id_user)

        categories = [item.to_dict() for item in ExerciseCategory.query.order_by(ExerciseCategory.name.asc()).all()]
        patterns = [item.to_dict() for item in MovementPattern.query.order_by(MovementPattern.name.asc()).all()]
        progression_levels = [
            item.to_dict() for item in ProgressionLevel.query.order_by(ProgressionLevel.id_progression.asc()).all()
        ]
        wod_types = [item.to_dict() for item in WodType.query.order_by(WodType.name.asc()).all()]

        exercises = []
        for item in Exercise.query.order_by(Exercise.name.asc()).all():
            payload = item.to_dict()
            category = ExerciseCategory.query.get(item.id_category)
            pattern = MovementPattern.query.get(item.id_pattern)
            progression = ProgressionLevel.query.get(item.id_progression)
            exercise_type = ExerciseType.query.get(item.id_type)
            payload["category_name"] = category.name if category else None
            payload["pattern_name"] = pattern.name if pattern else None
            payload["progression_name"] = progression.name if progression else None
            payload["type_name"] = exercise_type.name if exercise_type else None
            exercises.append(payload)

        return {
            "exercises": exercises,
            "categories": categories,
            "patterns": patterns,
            "progression_levels": progression_levels,
            "wod_types": wod_types,
        }
