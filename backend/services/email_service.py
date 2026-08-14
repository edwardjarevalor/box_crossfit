import smtplib
from email.message import EmailMessage

from flask import current_app


class EmailService:

    @staticmethod
    def send(recipient, subject, message):
        if not recipient or not current_app.config.get("SMTP_ENABLED"):
            return False

        host = current_app.config.get("SMTP_HOST")
        sender = current_app.config.get("SMTP_FROM_EMAIL")
        if not host or not sender:
            current_app.logger.warning("SMTP habilitado sin SMTP_HOST o SMTP_FROM_EMAIL")
            return False

        email = EmailMessage()
        email["From"] = sender
        email["To"] = recipient
        email["Subject"] = subject
        email.set_content(message)

        try:
            with smtplib.SMTP(
                host,
                current_app.config["SMTP_PORT"],
                timeout=current_app.config["SMTP_TIMEOUT_SECONDS"],
            ) as client:
                if current_app.config.get("SMTP_USE_TLS"):
                    client.starttls()
                username = current_app.config.get("SMTP_USERNAME")
                if username:
                    client.login(username, current_app.config.get("SMTP_PASSWORD") or "")
                client.send_message(email)
        except (OSError, smtplib.SMTPException) as error:
            current_app.logger.warning("No se pudo enviar correo SMTP: %s", error)
            return False

        return True