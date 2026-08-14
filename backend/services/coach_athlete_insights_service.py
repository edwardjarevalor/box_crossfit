from backend.models.athletes import Athlete
from backend.models.attendance import Attendance
from backend.models.catalog_conditions import CatalogCondition
from backend.models.classes import Class
from backend.models.exercise_categories import ExerciseCategory
from backend.models.exercises import Exercise
from backend.models.medical_conditions import MedicalCondition
from backend.models.medical_evaluations import MedicalEvaluation
from backend.models.medical_restrictions import MedicalRestriction
from backend.models.personal_records import PersonalRecord
from backend.models.reservations import Reservation
from backend.models.user_profiles import UserProfile


class CoachAthleteInsightsService:

    @staticmethod
    def _ensure_coach_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile or profile.id_coach is None:
            raise ValueError("El usuario autenticado no tiene perfil de coach")

    @staticmethod
    def _athlete_payload(athlete):
        payload = athlete.to_dict()
        birthdate = payload.get("birthdate")
        if birthdate is not None:
            payload["birthdate"] = birthdate.isoformat()
        return payload

    @staticmethod
    def class_athletes(id_user, id_class):
        CoachAthleteInsightsService._ensure_coach_user(id_user)

        class_item = Class.query.get(id_class)
        if not class_item:
            raise ValueError("Clase no encontrada")

        reservation_rows = Reservation.query.filter_by(id_class=id_class).all()
        athlete_ids = sorted({row.id_athlete for row in reservation_rows})
        athletes = Athlete.query.filter(Athlete.id_athlete.in_(athlete_ids)).all() if athlete_ids else []

        return {
            "id_class": id_class,
            "class_name": class_item.name,
            "count": len(athletes),
            "athletes": [CoachAthleteInsightsService._athlete_payload(a) for a in athletes],
        }

    @staticmethod
    def athlete_details(id_user, id_athlete):
        CoachAthleteInsightsService._ensure_coach_user(id_user)

        athlete = Athlete.query.get(id_athlete)
        if not athlete:
            return None

        conditions = []
        for item in MedicalCondition.query.filter_by(id_athlete=id_athlete).all():
            condition_name = None
            if item.id_condition is not None:
                condition = CatalogCondition.query.get(item.id_condition)
                condition_name = condition.name if condition else None
            conditions.append(
                {
                    "id_medical_condition": item.id_medical_condition,
                    "id_condition": item.id_condition,
                    "condition_name": condition_name,
                    "notes": item.notes,
                }
            )

        restrictions = [
            {
                "id_medical_restriction": item.id_medical_restriction,
                "description": item.description,
            }
            for item in MedicalRestriction.query.filter_by(id_athlete=id_athlete).all()
        ]

        evaluations = [item.to_dict() for item in MedicalEvaluation.query.filter_by(id_athlete=id_athlete).all()]

        pr_items = (
            PersonalRecord.query.filter_by(id_athlete=id_athlete)
            .order_by(PersonalRecord.date.desc(), PersonalRecord.id_pr.desc())
            .limit(20)
            .all()
        )

        prs = []
        for pr in pr_items:
            pr_payload = pr.to_dict()
            exercise = Exercise.query.get(pr.id_exercise)
            if exercise:
                pr_payload["exercise_name"] = exercise.name
                category = ExerciseCategory.query.get(exercise.id_category)
                pr_payload["exercise_category"] = category.name if category else None
            else:
                pr_payload["exercise_name"] = None
                pr_payload["exercise_category"] = None
            pr_payload["pr_type_name"] = pr.pr_type.name if pr.pr_type else None
            prs.append(pr_payload)

        attendance_rows = (
            Attendance.query.filter_by(id_athlete=id_athlete)
            .order_by(Attendance.registration_time.desc(), Attendance.id_attendance.desc())
            .limit(50)
            .all()
        )

        attendance_history = []
        for row in attendance_rows:
            class_item = Class.query.get(row.id_class)
            row_payload = row.to_dict()
            row_payload["class_name"] = class_item.name if class_item else None
            attendance_history.append(row_payload)

        measurements = [m.to_dict() for m in athlete.body_measurements[-20:]]
        measurements.sort(key=lambda m: m.get("date", ""), reverse=True)

        progress_general = {
            "total_prs": PersonalRecord.query.filter_by(id_athlete=id_athlete).count(),
            "total_measurements": len(athlete.body_measurements),
            "total_attendance_records": Attendance.query.filter_by(id_athlete=id_athlete).count(),
        }

        return {
            "athlete_profile": CoachAthleteInsightsService._athlete_payload(athlete),
            "medical_conditions": conditions,
            "medical_restrictions": restrictions,
            "medical_evaluations": evaluations,
            "prs": prs,
            "body_measurements": measurements,
            "attendance_history": attendance_history,
            "progress_general": progress_general,
        }
