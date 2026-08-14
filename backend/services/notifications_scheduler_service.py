from datetime import date, datetime, timedelta

from backend.app.extensions import db
from backend.models.body_measurements import BodyMeasurement
from backend.models.invoices import Invoice
from backend.models.memberships import Membership
from backend.models.notifications_config import NotificationsConfig
from backend.models.notifications_log import NotificationsLog
from backend.models.payment_methods import PaymentMethod
from backend.models.payments import Payment
from backend.models.personal_records import PersonalRecord
from backend.models.reservations import Reservation
from backend.models.status_invoices import StatusInvoice
from backend.models.status_memberships import StatusMembership
from backend.models.status_notifications import StatusNotification
from backend.models.status_reservations import StatusReservation
from backend.models.type_notifications import TypeNotification
from backend.models.user_profiles import UserProfile
from backend.services.email_service import EmailService
from backend.services.invoices_service import InvoicesService


class NotificationsSchedulerService:

    @staticmethod
    def _membership_status_id(name):
        status = StatusMembership.query.filter(
            db.func.lower(StatusMembership.name) == name.lower()
        ).first()
        return status.id_status_membership if status else None

    @staticmethod
    def _get_type_id(name):
        item = TypeNotification.query.filter_by(name=name).first()
        return item.id_type_notification if item else None

    @staticmethod
    def _get_status_sent_id():
        item = StatusNotification.query.filter_by(name="Sent").first()
        if not item:
            item = StatusNotification.query.order_by(StatusNotification.id_status_notification.asc()).first()
        return item.id_status_notification if item else None

    @staticmethod
    def _user_for_athlete(id_athlete):
        profile = UserProfile.query.filter_by(id_athlete=id_athlete).first()
        return profile.id_user if profile else None

    @staticmethod
    def _exists_today(id_user, id_type_notification, message):
        start = datetime.combine(date.today(), datetime.min.time())
        return (
            NotificationsLog.query.filter_by(
                id_user=id_user,
                id_type_notification=id_type_notification,
                message=message,
            )
            .filter(NotificationsLog.timestamp >= start)
            .first()
            is not None
        )

    @staticmethod
    def _enqueue(id_user, type_name, message, sent_status_id, created, recipient_email=None, subject=None):
        type_id = NotificationsSchedulerService._get_type_id(type_name)
        if id_user and type_id:
            if NotificationsSchedulerService._exists_today(id_user, type_id, message):
                return

            created.append(
                NotificationsLog(
                    id_user=id_user,
                    id_type_notification=type_id,
                    id_status_notification=sent_status_id,
                    message=message,
                    timestamp=datetime.utcnow(),
                )
            )
        if recipient_email:
            EmailService.send(recipient_email, subject or type_name, message)

    @staticmethod
    def run_scheduler(id_box=None, days_membership=3, delinquency_days=5):
        sent_status_id = NotificationsSchedulerService._get_status_sent_id()
        if not sent_status_id:
            raise ValueError("No existe status_notifications para registrar envios")

        configs_query = NotificationsConfig.query.filter_by(enabled=True)
        if id_box is not None:
            configs_query = configs_query.filter_by(id_box=id_box)
        configs = configs_query.all()

        if not configs:
            return {"processed_boxes": 0, "created_notifications": 0, "items": []}

        created = []
        items = []
        today = date.today()

        paid_status = StatusInvoice.query.filter(StatusInvoice.name_status.in_(["Pagada", "Paid"])).first()
        cancelled_res = StatusReservation.query.filter(StatusReservation.name.in_(["Cancelled", "Cancelada"])).first()
        reserved_res = StatusReservation.query.filter(StatusReservation.name.in_(["Reserved", "Reservada"])).first()

        one_day_ago = today - timedelta(days=1)

        for config in configs:
            box_item_count_before = len(created)

            memberships = [
                membership for membership in Membership.query.all()
                if membership.athlete and membership.athlete.id_box == config.id_box
            ]
            paid_invoice_status = StatusInvoice.query.filter(
                StatusInvoice.name_status.in_(["Pagada", "Paid"])
            ).first()
            suspended_membership_status_id = NotificationsSchedulerService._membership_status_id("Suspendida")

            for membership in memberships:
                user_id = NotificationsSchedulerService._user_for_athlete(membership.id_athlete)
                if membership.end_date - timedelta(days=5) == today:
                    invoice, invoice_created = InvoicesService.create_cycle_invoice(membership, today)
                    if invoice_created:
                        message = (
                            f"Factura {invoice.invoice_number} emitida para {membership.type.name}: "
                            f"{invoice.period_start.isoformat()} al {invoice.period_end.isoformat()}. "
                            f"Total: {invoice.total_amount}."
                        )
                        NotificationsSchedulerService._enqueue(
                            user_id,
                            "Invoice Issued",
                            message,
                            sent_status_id,
                            created,
                            membership.athlete.email,
                            f"Factura {invoice.invoice_number} emitida",
                        )

                if membership.end_date == today:
                    NotificationsSchedulerService._enqueue(
                        user_id,
                        "Membership Expiration Reminder",
                        f"Hoy es la fecha de corte de tu membresia: {today.isoformat()}.",
                        sent_status_id,
                        created,
                        membership.athlete.email,
                        "Recordatorio de fecha de corte",
                    )

                if membership.end_date + timedelta(days=delinquency_days) == today:
                    invoice = Invoice.query.filter_by(
                        id_membership=membership.id_membership,
                        period_end=membership.end_date,
                    ).first()
                    is_paid = paid_invoice_status and invoice and invoice.id_status_invoice == paid_invoice_status.id_status
                    if invoice and not is_paid and suspended_membership_status_id:
                        membership.id_status = suspended_membership_status_id
                        NotificationsSchedulerService._enqueue(
                            user_id,
                            "Delinquency Alert",
                            f"Tu membresia fue suspendida por falta de pago de la factura {invoice.invoice_number}.",
                            sent_status_id,
                            created,
                            membership.athlete.email,
                            "Membresía suspendida por falta de pago",
                        )

            overdue_invoices_query = Invoice.query.filter(Invoice.due_date < datetime.utcnow())
            if paid_status:
                overdue_invoices_query = overdue_invoices_query.filter(Invoice.id_status_invoice != paid_status.id_status)
            overdue_invoices = overdue_invoices_query.all()

            for invoice in overdue_invoices:
                user_id = NotificationsSchedulerService._user_for_athlete(invoice.id_athlete)
                delta_days = (today - invoice.due_date.date()).days
                if delta_days >= delinquency_days:
                    message = (
                        f"Alerta de morosidad: factura {invoice.id_invoice} vencida hace {delta_days} dias."
                    )
                    NotificationsSchedulerService._enqueue(
                        user_id,
                        "Delinquency Alert",
                        message,
                        sent_status_id,
                        created,
                    )

            recent_payments = Payment.query.filter(Payment.date >= one_day_ago).all()
            for payment in recent_payments:
                membership = Membership.query.get(payment.id_membership)
                if not membership:
                    continue
                user_id = NotificationsSchedulerService._user_for_athlete(membership.id_athlete)
                method = PaymentMethod.query.get(payment.id_payment_method)
                method_name = method.name if method else "metodo desconocido"
                message = f"Pago confirmado por {payment.amount} via {method_name}."
                NotificationsSchedulerService._enqueue(
                    user_id,
                    "Payment Confirmation",
                    message,
                    sent_status_id,
                    created,
                )

            recent_reservations = Reservation.query.filter(Reservation.reservation_date >= one_day_ago).all()
            for reservation in recent_reservations:
                user_id = NotificationsSchedulerService._user_for_athlete(reservation.id_athlete)
                if cancelled_res and reservation.id_status == cancelled_res.id_status_reservation:
                    NotificationsSchedulerService._enqueue(
                        user_id,
                        "Reservation Cancellation",
                        f"Tu reservacion #{reservation.id_reservation} fue cancelada.",
                        sent_status_id,
                        created,
                    )
                elif reserved_res and reservation.id_status == reserved_res.id_status_reservation:
                    NotificationsSchedulerService._enqueue(
                        user_id,
                        "Reservation Confirmation",
                        f"Tu reservacion #{reservation.id_reservation} fue confirmada.",
                        sent_status_id,
                        created,
                    )

            recent_measurements = BodyMeasurement.query.filter(BodyMeasurement.date >= one_day_ago).all()
            for measurement in recent_measurements:
                user_id = NotificationsSchedulerService._user_for_athlete(measurement.id_athlete)
                message = (
                    f"Resumen de medidas: peso={measurement.weight}, grasa={measurement.body_fat}, masa={measurement.muscle_mass}."
                )
                NotificationsSchedulerService._enqueue(
                    user_id,
                    "Body Measurements Summary",
                    message,
                    sent_status_id,
                    created,
                )

            recent_prs = PersonalRecord.query.filter(PersonalRecord.date >= one_day_ago).all()
            for pr_item in recent_prs:
                user_id = NotificationsSchedulerService._user_for_athlete(pr_item.id_athlete)
                message = f"Resumen PR: ejercicio {pr_item.id_exercise}, valor {pr_item.value}."
                NotificationsSchedulerService._enqueue(
                    user_id,
                    "PR Summary",
                    message,
                    sent_status_id,
                    created,
                )

            admin_profiles = UserProfile.query.filter(UserProfile.id_athlete.is_(None), UserProfile.id_coach.is_(None)).all()
            for profile in admin_profiles:
                NotificationsSchedulerService._enqueue(
                    profile.id_user,
                    "Scheduler Run",
                    f"Scheduler ejecutado para box {config.id_box}.",
                    sent_status_id,
                    created,
                )

            items.append(
                {
                    "id_box": config.id_box,
                    "created": len(created) - box_item_count_before,
                }
            )

        if created:
            db.session.add_all(created)
        if created or db.session.new or db.session.dirty:
            db.session.commit()

        return {
            "processed_boxes": len(configs),
            "created_notifications": len(created),
            "items": items,
        }
