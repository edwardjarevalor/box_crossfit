from datetime import datetime

from backend.app.extensions import db
from backend.models.attendance import Attendance
from backend.models.classes import Class
from backend.models.user_profiles import UserProfile


class CoachAttendanceControlService:

    @staticmethod
    def _ensure_coach_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile or profile.id_coach is None:
            raise ValueError("El usuario autenticado no tiene perfil de coach")

    @staticmethod
    def _parse_datetime(value):
        if value in (None, ""):
            return datetime.utcnow()
        if isinstance(value, datetime):
            return value
        raw = str(value).strip()
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(raw, fmt)
            except ValueError:
                continue
        raise ValueError("registration_time debe tener formato YYYY-MM-DDTHH:MM:SS")

    @staticmethod
    def register_attendance(id_user, data):
        CoachAttendanceControlService._ensure_coach_user(id_user)
        required = ["id_athlete", "id_class", "id_schedule", "id_box"]
        missing = [f for f in required if f not in data or data[f] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        row = Attendance(
            id_athlete=data.get("id_athlete"),
            id_class=data.get("id_class"),
            id_schedule=data.get("id_schedule"),
            id_box=data.get("id_box"),
            registration_time=CoachAttendanceControlService._parse_datetime(data.get("registration_time")),
            attended=True,
            absence_note=None,
        )
        db.session.add(row)
        db.session.commit()
        return row

    @staticmethod
    def mark_absence(id_user, data):
        CoachAttendanceControlService._ensure_coach_user(id_user)
        required = ["id_athlete", "id_class", "id_schedule", "id_box"]
        missing = [f for f in required if f not in data or data[f] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        row = Attendance(
            id_athlete=data.get("id_athlete"),
            id_class=data.get("id_class"),
            id_schedule=data.get("id_schedule"),
            id_box=data.get("id_box"),
            registration_time=CoachAttendanceControlService._parse_datetime(data.get("registration_time")),
            attended=False,
            absence_note=data.get("absence_note"),
        )
        db.session.add(row)
        db.session.commit()
        return row

    @staticmethod
    def history_by_class(id_user, id_class):
        CoachAttendanceControlService._ensure_coach_user(id_user)
        class_item = Class.query.get(id_class)
        if not class_item:
            raise ValueError("Clase no encontrada")

        rows = (
            Attendance.query.filter_by(id_class=id_class)
            .order_by(Attendance.registration_time.desc(), Attendance.id_attendance.desc())
            .all()
        )

        return {
            "id_class": id_class,
            "class_name": class_item.name,
            "count": len(rows),
            "items": [r.to_dict() for r in rows],
        }

    @staticmethod
    def history_by_athlete(id_user, id_athlete):
        CoachAttendanceControlService._ensure_coach_user(id_user)
        rows = (
            Attendance.query.filter_by(id_athlete=id_athlete)
            .order_by(Attendance.registration_time.desc(), Attendance.id_attendance.desc())
            .all()
        )

        payload = []
        for row in rows:
            item = row.to_dict()
            class_item = Class.query.get(row.id_class)
            item["class_name"] = class_item.name if class_item else None
            payload.append(item)

        return {
            "id_athlete": id_athlete,
            "count": len(payload),
            "items": payload,
        }
