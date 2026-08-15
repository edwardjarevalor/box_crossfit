from datetime import date, datetime

from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.athlete_notes import AthleteNote
from backend.models.athletes import Athlete
from backend.models.body_measurements import BodyMeasurement
from backend.models.classes import Class
from backend.models.class_sessions import ClassSession
from backend.models.exercise_categories import ExerciseCategory
from backend.models.exercises import Exercise
from backend.models.invoices import Invoice
from backend.models.medical_conditions import MedicalCondition
from backend.models.medical_evaluations import MedicalEvaluation
from backend.models.medical_restrictions import MedicalRestriction
from backend.models.medical_risks import MedicalRisk
from backend.models.memberships import Membership
from backend.models.notifications_log import NotificationsLog
from backend.models.payment_discounts import PaymentDiscount
from backend.models.payments import Payment
from backend.models.personal_records import PersonalRecord
from backend.models.planning_control import PlanningControl
from backend.models.reservations import Reservation
from backend.models.schedules import Schedule
from backend.models.status_memberships import StatusMembership
from backend.models.status_reservations import StatusReservation
from backend.models.type_memberships import TypeMembership
from backend.models.type_notifications import TypeNotification
from backend.models.user_profiles import UserProfile
from backend.models.users import User
from backend.models.wods import Wod


class AthleteAppService:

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
    def _parse_date(value, field_name, default_today=False):
        if value in (None, ""):
            if default_today:
                return date.today()
            raise ValueError(f"{field_name} es requerido")

        if isinstance(value, date):
            return value

        raw = str(value).strip()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} debe tener formato YYYY-MM-DD")

    @staticmethod
    def _athlete_profile_for_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile or profile.id_athlete is None:
            raise ValueError("El usuario autenticado no tiene perfil de atleta")

        return profile

    @staticmethod
    def _athlete_for_user(id_user):
        profile = AthleteAppService._athlete_profile_for_user(id_user)
        athlete = Athlete.query.get(profile.id_athlete)
        if not athlete:
            raise ValueError("Atleta no encontrado")
        return profile, athlete

    @staticmethod
    def _reservation_status_id_by_name(name_candidates):
        rows = StatusReservation.query.all()
        for row in rows:
            normalized = (row.name or "").strip().lower()
            if normalized in name_candidates:
                return row.id_status_reservation
        return rows[0].id_status_reservation if rows else None

    @staticmethod
    def _membership_status_name(id_status):
        if id_status is None:
            return None
        status = StatusMembership.query.get(id_status)
        return status.name if status else None

    @staticmethod
    def _membership_type_name(id_type):
        if id_type is None:
            return None
        row = TypeMembership.query.get(id_type)
        return row.name if row else None

    @staticmethod
    def _memberships_for_athlete(id_athlete):
        return (
            Membership.query.filter(
                db.or_(
                    Membership.id_athlete == id_athlete,
                    Membership.members.any(Athlete.id_athlete == id_athlete),
                )
            )
            .order_by(Membership.end_date.desc(), Membership.id_membership.desc())
            .all()
        )

    @staticmethod
    def athlete_home(id_user, target_date=None):
        profile, athlete = AthleteAppService._athlete_for_user(id_user)
        parsed_date = AthleteAppService._parse_date(target_date, "date", default_today=True)

        reservation = (
            Reservation.query.filter(
                Reservation.id_athlete == athlete.id_athlete,
                Reservation.reservation_date >= parsed_date,
            )
            .order_by(Reservation.reservation_date.asc(), Reservation.id_reservation.asc())
            .first()
        )

        next_reservation = None
        if reservation:
            class_item = Class.query.get(reservation.id_class)
            next_reservation = reservation.to_dict()
            next_reservation["class_name"] = class_item.name if class_item else None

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

        notifications = (
            NotificationsLog.query.filter_by(id_user=profile.id_user)
            .order_by(NotificationsLog.timestamp.desc(), NotificationsLog.id_notification.desc())
            .limit(5)
            .all()
        )

        memberships = AthleteAppService._memberships_for_athlete(athlete.id_athlete)
        membership_payload = None
        if memberships:
            current = memberships[0]
            membership_payload = current.to_dict()
            membership_payload["status_name"] = AthleteAppService._membership_status_name(current.id_status)
            membership_payload["type_name"] = AthleteAppService._membership_type_name(current.id_type)

        progress_general = {
            "total_prs": PersonalRecord.query.filter_by(id_athlete=athlete.id_athlete).count(),
            "total_measurements": BodyMeasurement.query.filter_by(id_athlete=athlete.id_athlete).count(),
            "total_reservations": Reservation.query.filter_by(id_athlete=athlete.id_athlete).count(),
        }

        return {
            "date": parsed_date.isoformat(),
            "next_reserved_class": next_reservation,
            "wod_today": wod_payload,
            "progress_general": progress_general,
            "important_notifications": [n.to_dict() for n in notifications],
            "membership_status": membership_payload,
        }

    @staticmethod
    def class_booking_availability(id_user, target_date):
        _, athlete = AthleteAppService._athlete_for_user(id_user)
        parsed_date = AthleteAppService._parse_date(target_date, "date", default_today=True)

        weekday_names = AthleteAppService.WEEKDAY_NAME_BY_ISO.get(parsed_date.isoweekday(), set())
        schedules = []
        for class_item in Class.query.order_by(Class.id_class.asc()).all():
            for schedule in class_item.schedules:
                weekday_name = (schedule.weekday.name if schedule.weekday else "").strip().lower()
                if weekday_name not in weekday_names:
                    continue

                class_session = ClassSession.query.filter_by(
                    id_schedule=schedule.id_schedule,
                    date=parsed_date,
                ).first()
                if not class_session:
                    continue

                cancelled_id = AthleteAppService._reservation_status_id_by_name({"cancelled", "cancelada"})
                reservation_query = Reservation.query.filter(
                    Reservation.id_class == class_item.id_class,
                    Reservation.id_schedule == schedule.id_schedule,
                    Reservation.reservation_date == parsed_date,
                )
                if cancelled_id is not None:
                    reservation_query = reservation_query.filter(Reservation.id_status != cancelled_id)

                reserved_count = reservation_query.count()
                remaining = max((class_item.capacity or 0) - reserved_count, 0)

                schedules.append(
                    {
                        "class": class_item.to_dict(),
                        "schedule": schedule.to_dict(),
                        "class_session": class_session.to_dict(),
                        "date": parsed_date.isoformat(),
                        "reserved_count": reserved_count,
                        "remaining_capacity": remaining,
                        "is_available": remaining > 0,
                        "athlete_id": athlete.id_athlete,
                    }
                )

        return {
            "date": parsed_date.isoformat(),
            "count": len(schedules),
            "items": schedules,
        }

    @staticmethod
    def reserve_class(id_user, data):
        _, athlete = AthleteAppService._athlete_for_user(id_user)
        if not data:
            raise ValueError("Se requiere un JSON con datos de reservacion")

        id_class = data.get("id_class")
        if id_class in (None, ""):
            raise ValueError("id_class es requerido")

        id_schedule = data.get("id_schedule")
        if id_schedule in (None, ""):
            raise ValueError("id_schedule es requerido")

        parsed_date = AthleteAppService._parse_date(data.get("reservation_date"), "reservation_date", default_today=True)

        class_item = Class.query.get(id_class)
        if not class_item:
            raise ValueError("Clase no encontrada")

        schedule = Schedule.query.get(id_schedule)
        if not schedule or schedule.id_class != class_item.id_class:
            raise ValueError("El horario seleccionado no pertenece a la clase")

        class_session = ClassSession.query.filter_by(
            id_schedule=schedule.id_schedule,
            date=parsed_date,
        ).first()
        if not class_session:
            raise ValueError("No hay una sesión de entrenamiento programada para ese horario y fecha")

        cancelled_id = AthleteAppService._reservation_status_id_by_name({"cancelled", "cancelada"})
        existing_same_class = Reservation.query.filter_by(
            id_athlete=athlete.id_athlete,
            id_class=id_class,
            reservation_date=parsed_date,
        )
        if cancelled_id is not None:
            existing_same_class = existing_same_class.filter(Reservation.id_status != cancelled_id)
        if existing_same_class.first():
            raise ValueError("Ya tienes una reservacion activa para esa clase y fecha")

        existing = (
            Reservation.query.join(Schedule, Schedule.id_schedule == Reservation.id_schedule)
            .filter(
                Reservation.id_athlete == athlete.id_athlete,
                Reservation.reservation_date == parsed_date,
                Schedule.start_time == schedule.start_time,
                Schedule.end_time == schedule.end_time,
            )
        )
        if cancelled_id is not None:
            existing = existing.filter(Reservation.id_status != cancelled_id)

        if existing.first():
            raise ValueError("Ya tienes una reservacion activa para ese horario y fecha")

        reserved_id = AthleteAppService._reservation_status_id_by_name({"reserved", "reservada"})
        if reserved_id is None:
            raise ValueError("No existe estatus de reservacion para apartar cupo")

        reserved_query = Reservation.query.filter(
            Reservation.id_schedule == schedule.id_schedule,
            Reservation.reservation_date == parsed_date,
        )
        if cancelled_id is not None:
            reserved_query = reserved_query.filter(Reservation.id_status != cancelled_id)
        if reserved_query.count() >= (class_item.capacity or 0):
            raise ValueError("No hay cupos disponibles para este horario")

        row = Reservation(
            id_athlete=athlete.id_athlete,
            id_class=id_class,
            id_schedule=schedule.id_schedule,
            id_status=reserved_id,
            reservation_date=parsed_date,
        )

        db.session.add(row)
        db.session.commit()
        return row

    @staticmethod
    def cancel_reservation(id_user, id_reservation):
        _, athlete = AthleteAppService._athlete_for_user(id_user)

        row = Reservation.query.get(id_reservation)
        if not row:
            return None
        if row.id_athlete != athlete.id_athlete:
            raise ValueError("No puedes cancelar una reservacion de otro atleta")

        cancelled_id = AthleteAppService._reservation_status_id_by_name({"cancelled", "cancelada"})
        if cancelled_id is None:
            raise ValueError("No existe estatus de reservacion cancelada")

        row.id_status = cancelled_id
        db.session.commit()
        return row

    @staticmethod
    def booking_history(id_user):
        _, athlete = AthleteAppService._athlete_for_user(id_user)
        rows = (
            Reservation.query.filter_by(id_athlete=athlete.id_athlete)
            .order_by(Reservation.reservation_date.desc(), Reservation.id_reservation.desc())
            .all()
        )

        items = []
        for row in rows:
            item = row.to_dict()
            class_item = Class.query.get(row.id_class)
            status = StatusReservation.query.get(row.id_status)
            item["class_name"] = class_item.name if class_item else None
            item["status_name"] = status.name if status else None
            items.append(item)

        return {
            "count": len(items),
            "items": items,
        }

    @staticmethod
    def my_membership(id_user):
        _, athlete = AthleteAppService._athlete_for_user(id_user)

        memberships = AthleteAppService._memberships_for_athlete(athlete.id_athlete)
        membership_ids = [m.id_membership for m in memberships]

        payments = (
            Payment.query.filter(Payment.id_membership.in_(membership_ids)).order_by(Payment.date.desc()).all()
            if membership_ids
            else []
        )
        invoices = (
            Invoice.query.filter_by(id_athlete=athlete.id_athlete)
            .order_by(Invoice.issue_date.desc(), Invoice.id_invoice.desc())
            .all()
        )

        discount_links = {}
        payment_ids = [p.id_payment for p in payments]
        if payment_ids:
            for link in PaymentDiscount.query.filter(PaymentDiscount.id_payment.in_(payment_ids)).all():
                discount_links.setdefault(link.id_payment, []).append(link.to_dict())

        memberships_payload = []
        for m in memberships:
            item = m.to_dict()
            item["status_name"] = AthleteAppService._membership_status_name(m.id_status)
            item["type_name"] = AthleteAppService._membership_type_name(m.id_type)
            memberships_payload.append(item)

        payments_payload = []
        for payment in payments:
            item = payment.to_dict()
            item["discounts"] = discount_links.get(payment.id_payment, [])
            payments_payload.append(item)

        return {
            "memberships": memberships_payload,
            "payments": payments_payload,
            "invoices": [i.to_dict() for i in invoices],
        }

    @staticmethod
    def register_payment(id_user, data):
        from backend.services.payments_service import PaymentsService

        _, athlete = AthleteAppService._athlete_for_user(id_user)
        if not data:
            raise ValueError("Se requiere un JSON con datos de pago")

        membership = Membership.query.get(data.get("id_membership"))
        if not membership:
            raise ValueError("Membresia no encontrada")
        if athlete.id_athlete not in membership.to_dict()["member_ids"]:
            raise ValueError("No puedes registrar pagos para otra membresia")

        return PaymentsService.create_payment(data)

    @staticmethod
    def list_my_payments(id_user):
        _, athlete = AthleteAppService._athlete_for_user(id_user)

        membership_ids = [
            membership.id_membership
            for membership in AthleteAppService._memberships_for_athlete(athlete.id_athlete)
        ]
        if not membership_ids:
            return {"count": 0, "items": []}

        rows = (
            Payment.query.filter(Payment.id_membership.in_(membership_ids))
            .order_by(Payment.date.desc(), Payment.id_payment.desc())
            .all()
        )

        items = []
        for row in rows:
            item = row.to_dict()
            item["invoice"] = row.invoice.to_dict() if row.invoice else None
            item["discounts"] = [d.to_dict() for d in row.discounts]
            items.append(item)

        return {"count": len(items), "items": items}

    @staticmethod
    def my_performance(id_user):
        _, athlete = AthleteAppService._athlete_for_user(id_user)

        prs = (
            PersonalRecord.query.filter_by(id_athlete=athlete.id_athlete)
            .order_by(PersonalRecord.date.desc(), PersonalRecord.id_pr.desc())
            .all()
        )
        prs_payload = []
        for row in prs:
            item = row.to_dict()
            exercise = Exercise.query.get(row.id_exercise)
            item["exercise_name"] = exercise.name if exercise else None
            item["pr_type_name"] = row.pr_type.name if row.pr_type else None
            prs_payload.append(item)

        measurements = (
            BodyMeasurement.query.filter_by(id_athlete=athlete.id_athlete)
            .order_by(BodyMeasurement.date.desc(), BodyMeasurement.id_measurement.desc())
            .all()
        )
        measurements_payload = [m.to_dict() for m in measurements]

        comparison = None
        if len(measurements) >= 2:
            latest = measurements[0]
            previous = measurements[1]
            comparison = {
                "latest_date": latest.date.isoformat(),
                "previous_date": previous.date.isoformat(),
                "weight_delta": (latest.weight or 0) - (previous.weight or 0),
                "body_fat_delta": (latest.body_fat or 0) - (previous.body_fat or 0),
                "muscle_mass_delta": (latest.muscle_mass or 0) - (previous.muscle_mass or 0),
            }

        return {
            "prs": prs_payload,
            "measurements": measurements_payload,
            "comparison": comparison,
        }

    @staticmethod
    def my_health(id_user):
        _, athlete = AthleteAppService._athlete_for_user(id_user)

        conditions = [
            {
                "id_medical_condition": c.id_medical_condition,
                "id_condition": c.id_condition,
                "notes": c.notes,
            }
            for c in MedicalCondition.query.filter_by(id_athlete=athlete.id_athlete).all()
        ]

        restrictions = [
            {
                "id_medical_restriction": r.id_medical_restriction,
                "description": r.description,
            }
            for r in MedicalRestriction.query.filter_by(id_athlete=athlete.id_athlete).all()
        ]

        evaluations = [e.to_dict() for e in MedicalEvaluation.query.filter_by(id_athlete=athlete.id_athlete).all()]

        risks = [
            {
                "id_medical_risk": r.id_medical_risk,
                "description": r.description,
            }
            for r in MedicalRisk.query.filter_by(id_athlete=athlete.id_athlete).all()
        ]

        notes = []
        for item in AthleteNote.query.filter_by(id_athlete=athlete.id_athlete).order_by(AthleteNote.date.desc()).all():
            payload = {
                "id_note": item.id_note,
                "id_coach": item.id_coach,
                "date": item.date.isoformat() if item.date else None,
                "note": item.note,
            }
            notes.append(payload)

        return {
            "medical_conditions": conditions,
            "medical_restrictions": restrictions,
            "medical_evaluations": evaluations,
            "medical_risks": risks,
            "coach_recommendations": notes,
        }

    @staticmethod
    def my_notifications(id_user, limit=50):
        profile, _ = AthleteAppService._athlete_for_user(id_user)
        rows = (
            NotificationsLog.query.filter_by(id_user=profile.id_user)
            .order_by(NotificationsLog.timestamp.desc(), NotificationsLog.id_notification.desc())
            .limit(limit)
            .all()
        )

        payload = []
        for row in rows:
            item = row.to_dict()
            row_type = TypeNotification.query.get(row.id_type_notification)
            item["type_name"] = row_type.name if row_type else None
            payload.append(item)

        return {
            "count": len(payload),
            "items": payload,
        }

    @staticmethod
    def my_profile(id_user):
        profile, athlete = AthleteAppService._athlete_for_user(id_user)
        user = User.query.get(profile.id_user)

        athlete_payload = athlete.to_dict()
        if athlete_payload.get("birthdate") is not None:
            athlete_payload["birthdate"] = athlete_payload["birthdate"].isoformat()

        user_payload = user.to_dict() if user else None
        if user_payload is not None:
            user_payload.pop("password", None)
            for field in ("created_at", "updated_at"):
                if user_payload.get(field) is not None:
                    user_payload[field] = user_payload[field].isoformat()

        return {
            "user": user_payload,
            "athlete": athlete_payload,
        }

    @staticmethod
    def update_my_profile(id_user, data):
        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        profile, athlete = AthleteAppService._athlete_for_user(id_user)
        user = User.query.get(profile.id_user)

        athlete_fields = {
            "first_name",
            "last_name",
            "phone",
            "birthdate",
            "height",
            "weight",
            "photo_url",
        }
        user_fields = {"username", "email"}

        for field in athlete_fields:
            if field in data:
                value = data.get(field)
                if field == "birthdate" and value not in (None, ""):
                    value = AthleteAppService._parse_date(value, "birthdate")
                setattr(athlete, field, value)

        for field in user_fields:
            if field in data and user is not None:
                setattr(user, field, data.get(field))

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el perfil: valida email/username unicos")

        return AthleteAppService.my_profile(id_user)
