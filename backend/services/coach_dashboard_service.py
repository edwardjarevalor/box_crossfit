from datetime import date, datetime

from backend.models.attendance import Attendance
from backend.models.classes import Class
from backend.models.complementary import Complementary
from backend.models.notifications_log import NotificationsLog
from backend.models.planning_control import PlanningControl
from backend.models.reservations import Reservation
from backend.models.schedules import Schedule
from backend.models.skills import Skill
from backend.models.status_classes import StatusClass
from backend.models.strengths import Strength
from backend.models.user_profiles import UserProfile
from backend.models.warmups import Warmup
from backend.models.wods import Wod


class CoachDashboardService:

    WEEKDAY_NAME_BY_ISO = {
        1: {"monday", "lunes"},
        2: {"tuesday", "martes"},
        3: {"wednesday", "miercoles", "miércoles"},
        4: {"thursday", "jueves"},
        5: {"friday", "viernes"},
        6: {"saturday", "sabado", "sábado"},
        7: {"sunday", "domingo"},
    }

    @staticmethod
    def _parse_date(value, field_name):
        if value in (None, ""):
            return date.today()
        if isinstance(value, date):
            return value
        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD")

    @staticmethod
    def _coach_id_for_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile or profile.id_coach is None:
            raise ValueError("El usuario autenticado no tiene perfil de coach")
        return profile.id_coach

    @staticmethod
    def _schedules_for_coach(id_coach):
        return Schedule.query.filter(Schedule.id_coach == id_coach).all()

    @staticmethod
    def _is_schedule_on_date(schedule, target_date):
        weekday = getattr(schedule, "weekday", None)
        if not weekday or not weekday.name:
            return False

        current_names = CoachDashboardService.WEEKDAY_NAME_BY_ISO.get(target_date.isoweekday(), set())
        return weekday.name.strip().lower() in current_names

    @staticmethod
    def dashboard_summary(id_user, target_date=None):
        parsed_date = CoachDashboardService._parse_date(target_date, "date")
        id_coach = CoachDashboardService._coach_id_for_user(id_user)

        schedules = CoachDashboardService._schedules_for_coach(id_coach)
        today_schedules = [s for s in schedules if CoachDashboardService._is_schedule_on_date(s, parsed_date)]
        class_ids = {s.id_class for s in today_schedules}

        attendance_count = (
            Attendance.query.filter(Attendance.id_class.in_(class_ids)).count() if class_ids else 0
        )
        reservations_count = (
            Reservation.query.filter(
                Reservation.id_class.in_(class_ids),
                Reservation.reservation_date == parsed_date,
            ).count()
            if class_ids
            else 0
        )
        notifications_count = NotificationsLog.query.filter(
            NotificationsLog.timestamp >= datetime.combine(parsed_date, datetime.min.time())
        ).count()

        wod_today = (
            PlanningControl.query.filter(
                PlanningControl.date == parsed_date,
                PlanningControl.block_type.has(name="WOD"),
            )
            .order_by(PlanningControl.id_planning.asc())
            .first()
        )
        wod_payload = None
        if wod_today:
            wod = Wod.query.get(wod_today.id_block_reference)
            if wod:
                wod_payload = wod.to_dict()

        return {
            "date": parsed_date.isoformat(),
            "assigned_classes": len(class_ids),
            "coach_schedules_today": len(today_schedules),
            "attendance_realtime": attendance_count,
            "reservations_today": reservations_count,
            "important_notifications": notifications_count,
            "wod_today": wod_payload,
        }

    @staticmethod
    def my_classes(id_user, mode="day", target_date=None):
        parsed_date = CoachDashboardService._parse_date(target_date, "date")
        id_coach = CoachDashboardService._coach_id_for_user(id_user)

        schedules = CoachDashboardService._schedules_for_coach(id_coach)

        if mode == "day":
            selected = [s for s in schedules if CoachDashboardService._is_schedule_on_date(s, parsed_date)]
        elif mode == "week":
            selected = schedules
        else:
            raise ValueError("mode debe ser day o week")

        items = []
        for schedule in selected:
            class_item = schedule.class_ref
            status = StatusClass.query.get(schedule.id_status)
            status_desc = status.description if status else None
            reservations = Reservation.query.filter_by(id_class=schedule.id_class).count()
            attendance = Attendance.query.filter_by(id_class=schedule.id_class).count()

            items.append(
                {
                    "schedule": schedule.to_dict(),
                    "class": class_item.to_dict() if class_item else None,
                    "status": status_desc,
                    "athletes_enrolled": reservations,
                    "attendance_count": attendance,
                    "capacity": class_item.capacity if class_item else None,
                }
            )

        return {
            "mode": mode,
            "date": parsed_date.isoformat(),
            "count": len(items),
            "items": items,
        }

    @staticmethod
    def class_tools(id_user, target_date=None):
        parsed_date = CoachDashboardService._parse_date(target_date, "date")
        CoachDashboardService._coach_id_for_user(id_user)

        planning_items = PlanningControl.query.filter_by(date=parsed_date).all()

        payload = {
            "date": parsed_date.isoformat(),
            "planning_control": [item.to_dict() for item in planning_items],
            "warmups": [],
            "strengths": [],
            "skills": [],
            "complementary": [],
            "wods": [],
        }

        for item in planning_items:
            block_name = (item.block_type.name if item.block_type else "").strip().lower()
            ref_id = item.id_block_reference

            if block_name == "warmup":
                ref = Warmup.query.get(ref_id)
                if ref:
                    payload["warmups"].append(ref.to_dict())
            elif block_name == "strength":
                ref = Strength.query.get(ref_id)
                if ref:
                    payload["strengths"].append(ref.to_dict())
            elif block_name == "skill":
                ref = Skill.query.get(ref_id)
                if ref:
                    payload["skills"].append(ref.to_dict())
            elif block_name == "complementary":
                ref = Complementary.query.get(ref_id)
                if ref:
                    payload["complementary"].append(ref.to_dict())
            elif block_name == "wod":
                ref = Wod.query.get(ref_id)
                if ref:
                    payload["wods"].append(ref.to_dict())

        return payload
