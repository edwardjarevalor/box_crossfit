from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athletes import Athlete
from backend.models.classes import Class
from backend.models.reservations import Reservation
from backend.models.schedules import Schedule
from backend.models.status_reservations import StatusReservation


class ReservationsService:

    @staticmethod
    def _cancelled_status_ids():
        rows = StatusReservation.query.filter(
            StatusReservation.name.in_(["Cancelled", "Canceled", "Cancelada", "Cancelado"])
        ).all()
        return [row.id_status_reservation for row in rows]

    @staticmethod
    def _parse_date(value):
        if value in (None, ""):
            raise ValueError("reservation_date es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("reservation_date debe tener formato YYYY-MM-DD")

    @staticmethod
    def create_reservation(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos de la reservacion")

        required_fields = ["id_athlete", "id_class", "id_schedule", "id_status", "reservation_date"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        reservation_date = ReservationsService._parse_date(data.get("reservation_date"))
        ReservationsService._validate_references(
            data.get("id_athlete"), data.get("id_class"), data.get("id_schedule"), actor
        )
        ReservationsService._validate_business_rules(
            id_athlete=data.get("id_athlete"),
            id_class=data.get("id_class"),
            id_schedule=data.get("id_schedule"),
            reservation_date=reservation_date,
        )
        reservation = Reservation(
            id_athlete=data.get("id_athlete"),
            id_class=data.get("id_class"),
            id_schedule=data.get("id_schedule"),
            id_status=data.get("id_status"),
            reservation_date=reservation_date,
        )

        db.session.add(reservation)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear la reservacion: valida atleta, clase y estatus")

        return reservation

    @staticmethod
    def get_reservation(id_reservation, actor=None):
        return ReservationsService._query_in_scope(actor).filter(
            Reservation.id_reservation == id_reservation
        ).first()

    @staticmethod
    def update_reservation(id_reservation, data, actor=None):
        reservation = ReservationsService.get_reservation(id_reservation, actor=actor)
        if not reservation:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        next_athlete_id = data.get("id_athlete", reservation.id_athlete)
        next_class_id = data.get("id_class", reservation.id_class)
        next_schedule_id = data.get("id_schedule", reservation.id_schedule)
        next_reservation_date = (
            ReservationsService._parse_date(data.get("reservation_date"))
            if "reservation_date" in data
            else reservation.reservation_date
        )

        ReservationsService._validate_references(
            next_athlete_id,
            next_class_id,
            next_schedule_id,
            actor,
        )
        ReservationsService._validate_business_rules(
            id_athlete=next_athlete_id,
            id_class=next_class_id,
            id_schedule=next_schedule_id,
            reservation_date=next_reservation_date,
            exclude_reservation_id=reservation.id_reservation,
        )
        for field in ("id_athlete", "id_class", "id_schedule", "id_status"):
            if field in data:
                setattr(reservation, field, data[field])

        if "reservation_date" in data:
            reservation.reservation_date = next_reservation_date

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar la reservacion: valida atleta, clase y estatus")

        return reservation

    @staticmethod
    def cancel_reservation(id_reservation, actor=None):
        reservation = ReservationsService.get_reservation(id_reservation, actor=actor)
        if not reservation:
            return None

        cancelled_status = (
            StatusReservation.query.filter(
                StatusReservation.name.in_(["Cancelled", "Canceled", "Cancelada", "Cancelado"])
            )
            .order_by(StatusReservation.id_status_reservation.asc())
            .first()
        )

        if not cancelled_status:
            raise ValueError("No existe un estatus de cancelacion en status_reservations")

        reservation.id_status = cancelled_status.id_status_reservation
        db.session.commit()
        return reservation

    @staticmethod
    def delete_reservation(id_reservation, actor=None):
        reservation = ReservationsService.get_reservation(id_reservation, actor=actor)
        if not reservation:
            return None

        db.session.delete(reservation)
        db.session.commit()
        return True

    @staticmethod
    def list_reservations(actor=None):
        return ReservationsService._query_in_scope(actor).order_by(
            Reservation.id_reservation.asc()
        ).all()

    @staticmethod
    def _query_in_scope(actor=None):
        query = Reservation.query
        if actor is not None:
            query = query.join(Athlete).join(Class).filter(
                Athlete.id_box == actor.id_box,
                Class.id_box == actor.id_box,
            )
        return query

    @staticmethod
    def _validate_references(id_athlete, id_class, id_schedule, actor=None):
        athlete = Athlete.query.get(id_athlete)
        class_item = Class.query.get(id_class)
        schedule = Schedule.query.get(id_schedule)
        if not athlete:
            raise ValueError("El atleta seleccionado no existe")
        if not class_item:
            raise ValueError("La clase seleccionada no existe")
        if not schedule or schedule.id_class != class_item.id_class:
            raise ValueError("El horario seleccionado no pertenece a la clase")
        if actor is not None and athlete.id_box != actor.id_box:
            raise ValueError("El atleta seleccionado no pertenece a tu box")
        if actor is not None and class_item.id_box != actor.id_box:
            raise ValueError("La clase seleccionada no pertenece a tu box")

    @staticmethod
    def _validate_business_rules(id_athlete, id_class, id_schedule, reservation_date, exclude_reservation_id=None):
        class_item = Class.query.get(id_class)
        schedule = Schedule.query.get(id_schedule)
        if not class_item or not schedule:
            return

        cancelled_ids = ReservationsService._cancelled_status_ids()

        # Regla: el atleta no puede reservar más de una vez la misma clase en el mismo día.
        athlete_same_class_query = Reservation.query.filter(
            Reservation.id_athlete == id_athlete,
            Reservation.id_class == id_class,
            Reservation.reservation_date == reservation_date,
        )
        if cancelled_ids:
            athlete_same_class_query = athlete_same_class_query.filter(
                Reservation.id_status.notin_(cancelled_ids)
            )
        if exclude_reservation_id is not None:
            athlete_same_class_query = athlete_same_class_query.filter(
                Reservation.id_reservation != exclude_reservation_id
            )
        if athlete_same_class_query.first() is not None:
            raise ValueError(
                "El atleta ya tiene una reservacion para esa clase en ese día"
            )

        # Regla: el atleta no puede reservar dos clases en la misma franja horaria el mismo día.
        athlete_same_time_query = (
            Reservation.query.join(Schedule, Schedule.id_schedule == Reservation.id_schedule)
            .filter(
                Reservation.id_athlete == id_athlete,
                Reservation.reservation_date == reservation_date,
                Schedule.start_time == schedule.start_time,
                Schedule.end_time == schedule.end_time,
            )
        )
        if cancelled_ids:
            athlete_same_time_query = athlete_same_time_query.filter(
                Reservation.id_status.notin_(cancelled_ids)
            )
        if exclude_reservation_id is not None:
            athlete_same_time_query = athlete_same_time_query.filter(
                Reservation.id_reservation != exclude_reservation_id
            )
        if athlete_same_time_query.first() is not None:
            raise ValueError(
                "El atleta ya tiene una reservacion en ese mismo horario para ese día"
            )

        # Regla: no exceder la capacidad definida para la clase en ese horario y día.
        reserved_count_query = Reservation.query.filter(
            Reservation.id_schedule == id_schedule,
            Reservation.reservation_date == reservation_date,
        )
        if cancelled_ids:
            reserved_count_query = reserved_count_query.filter(
                Reservation.id_status.notin_(cancelled_ids)
            )
        if exclude_reservation_id is not None:
            reserved_count_query = reserved_count_query.filter(
                Reservation.id_reservation != exclude_reservation_id
            )

        if reserved_count_query.count() >= (class_item.capacity or 0):
            raise ValueError("No hay cupos disponibles para este horario")
