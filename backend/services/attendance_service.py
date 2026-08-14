from datetime import datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.attendance import Attendance
from backend.models.classes import Class
from backend.models.reservations import Reservation
from backend.models.schedules import Schedule
from backend.models.status_reservations import StatusReservation


class AttendanceService:

    @staticmethod
    def _parse_bool(value, field_name):
        if isinstance(value, bool):
            return value
        if value in (None, ""):
            return True

        raw = str(value).strip().lower()
        if raw in {"1", "true", "t", "yes", "y", "si"}:
            return True
        if raw in {"0", "false", "f", "no", "n"}:
            return False

        raise ValueError(f"{field_name} debe ser booleano")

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
    def create_attendance(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de asistencia")

        required_fields = ["id_reservation"] if actor is not None else [
            "id_athlete", "id_class", "id_schedule", "id_box"
        ]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        reservation = None
        if actor is not None:
            reservation = AttendanceService._get_reserved_reservation(
                data.get("id_reservation"), actor
            )
            id_athlete = reservation.id_athlete
            id_class = reservation.id_class
            id_schedule = reservation.id_schedule
            id_box = actor.id_box
        else:
            id_athlete = data.get("id_athlete")
            id_class = data.get("id_class")
            id_schedule = data.get("id_schedule")
            id_box = data.get("id_box")

        AttendanceService._validate_references(
            id_athlete, id_class, id_schedule, id_box
        )
        attendance = Attendance(
            id_athlete=id_athlete,
            id_class=id_class,
            id_schedule=id_schedule,
            id_reservation=reservation.id_reservation if reservation else data.get("id_reservation"),
            id_box=id_box,
            registration_time=AttendanceService._parse_datetime(data.get("registration_time")),
            attended=AttendanceService._parse_bool(data.get("attended", True), "attended"),
            absence_note=data.get("absence_note"),
        )

        db.session.add(attendance)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo registrar asistencia: valida atleta, clase, horario y box")

        return attendance

    @staticmethod
    def get_attendance(id_attendance, actor=None):
        return AttendanceService._query_in_scope(actor).filter(
            Attendance.id_attendance == id_attendance
        ).first()

    @staticmethod
    def update_attendance(id_attendance, data, actor=None):
        attendance = AttendanceService.get_attendance(id_attendance, actor=actor)
        if not attendance:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        id_box = actor.id_box if actor is not None else data.get("id_box", attendance.id_box)
        AttendanceService._validate_references(
            data.get("id_athlete", attendance.id_athlete),
            data.get("id_class", attendance.id_class),
            data.get("id_schedule", attendance.id_schedule),
            id_box,
        )
        for field in ("id_athlete", "id_class", "id_schedule"):
            if field in data:
                setattr(attendance, field, data[field])
        attendance.id_box = id_box

        if "registration_time" in data:
            attendance.registration_time = AttendanceService._parse_datetime(data.get("registration_time"))

        if "attended" in data:
            attendance.attended = AttendanceService._parse_bool(data.get("attended"), "attended")

        if "absence_note" in data:
            attendance.absence_note = data.get("absence_note")

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar asistencia: valida atleta, clase, horario y box")

        return attendance

    @staticmethod
    def delete_attendance(id_attendance, actor=None):
        attendance = AttendanceService.get_attendance(id_attendance, actor=actor)
        if not attendance:
            return None

        db.session.delete(attendance)
        db.session.commit()
        return True

    @staticmethod
    def list_attendance(actor=None):
        return AttendanceService._query_in_scope(actor).order_by(
            Attendance.id_attendance.asc()
        ).all()

    @staticmethod
    def _query_in_scope(actor=None):
        query = Attendance.query
        if actor is not None:
            query = query.filter(Attendance.id_box == actor.id_box)
        return query

    @staticmethod
    def _validate_references(id_athlete, id_class, id_schedule, id_box):
        athlete = Athlete.query.get(id_athlete)
        class_item = Class.query.get(id_class)
        schedule = Schedule.query.get(id_schedule)
        if not athlete or athlete.id_box != id_box:
            raise ValueError("El atleta seleccionado no pertenece a tu box")
        if not class_item or class_item.id_box != id_box:
            raise ValueError("La clase seleccionada no pertenece a tu box")
        if not schedule or schedule.id_class != class_item.id_class:
            raise ValueError("El horario seleccionado no pertenece a la clase")

    @staticmethod
    def _get_reserved_reservation(id_reservation, actor):
        reservation = Reservation.query.get(id_reservation)
        if not reservation:
            raise ValueError("La reserva seleccionada no existe")

        status = StatusReservation.query.get(reservation.id_status)
        is_reserved = status and status.name.lower() in {"reservada", "reserved"}
        if not is_reserved:
            raise ValueError("Solo se puede registrar asistencia para reservas con estatus Reservada")
        if not reservation.id_schedule:
            raise ValueError("La reserva seleccionada no tiene un horario asociado")

        AttendanceService._validate_references(
            reservation.id_athlete,
            reservation.id_class,
            reservation.id_schedule,
            actor.id_box,
        )
        return reservation
