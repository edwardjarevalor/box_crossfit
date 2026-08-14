from datetime import datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.classes import Class
from backend.models.coaches import Coach
from backend.models.schedules import Schedule


class SchedulesService:

    @staticmethod
    def _parse_time(value, field_name):
        if value in (None, ""):
            raise ValueError(f"{field_name} es requerido")

        if hasattr(value, "hour") and hasattr(value, "minute"):
            return value

        raw = str(value).strip()
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                return datetime.strptime(raw, fmt).time()
            except ValueError:
                continue

        raise ValueError(f"{field_name} debe tener formato HH:MM o HH:MM:SS")

    @staticmethod
    def create_schedule(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos del horario")

        required_fields = ["id_class", "id_coach", "id_weekday", "id_status", "start_time", "end_time"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        start_time = SchedulesService._parse_time(data.get("start_time"), "start_time")
        end_time = SchedulesService._parse_time(data.get("end_time"), "end_time")
        if end_time <= start_time:
            raise ValueError("end_time debe ser mayor que start_time")

        class_item = SchedulesService._get_class(data.get("id_class"), actor)
        if not class_item:
            raise ValueError("La clase seleccionada no pertenece a tu box")
        SchedulesService._validate_coach(data.get("id_coach"), class_item.id_box)

        schedule = Schedule(
            id_class=data.get("id_class"),
            id_coach=data.get("id_coach"),
            id_weekday=data.get("id_weekday"),
            id_status=data.get("id_status"),
            start_time=start_time,
            end_time=end_time,
        )

        db.session.add(schedule)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el horario: valida clase, dia y estatus")

        return schedule

    @staticmethod
    def get_schedule(id_schedule, actor=None):
        schedule = Schedule.query.get(id_schedule)
        if actor is not None and schedule and schedule.class_ref.id_box != actor.id_box:
            return None
        return schedule

    @staticmethod
    def update_schedule(id_schedule, data, actor=None):
        schedule = SchedulesService.get_schedule(id_schedule, actor=actor)
        if not schedule:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        class_id = data.get("id_class", schedule.id_class)
        class_item = SchedulesService._get_class(class_id, actor)
        if not class_item:
            raise ValueError("La clase seleccionada no pertenece a tu box")
        SchedulesService._validate_coach(data.get("id_coach", schedule.id_coach), class_item.id_box)

        for field in ("id_class", "id_coach", "id_weekday", "id_status"):
            if field in data:
                setattr(schedule, field, data[field])

        if "start_time" in data:
            schedule.start_time = SchedulesService._parse_time(data.get("start_time"), "start_time")

        if "end_time" in data:
            schedule.end_time = SchedulesService._parse_time(data.get("end_time"), "end_time")

        if schedule.end_time <= schedule.start_time:
            raise ValueError("end_time debe ser mayor que start_time")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el horario: valida clase, dia y estatus")

        return schedule

    @staticmethod
    def delete_schedule(id_schedule, actor=None):
        schedule = SchedulesService.get_schedule(id_schedule, actor=actor)
        if not schedule:
            return None

        db.session.delete(schedule)
        db.session.commit()
        return True

    @staticmethod
    def list_schedules(actor=None):
        query = Schedule.query.order_by(Schedule.id_schedule.asc())
        if actor is not None:
            query = query.join(Class).filter(Class.id_box == actor.id_box)
        return query.all()

    @staticmethod
    def _get_class(id_class, actor=None):
        class_item = Class.query.get(id_class)
        if actor is not None and class_item and class_item.id_box != actor.id_box:
            return None
        return class_item

    @staticmethod
    def _validate_coach(id_coach, id_box):
        coach = Coach.query.get(id_coach)
        if not coach or coach.id_box != id_box:
            raise ValueError("El coach seleccionado no pertenece al box de la clase")
