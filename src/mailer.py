import os
import smtplib
import logging

logger = logging.getLogger(__name__)


def send_registration_notification(new_username: str, new_email: str) -> bool:
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER", "")
    password = os.getenv("SMTP_PASSWORD", "")
    admin_email = os.getenv("ADMIN_EMAIL", "srpacifico@gmail.com")

    if not user or not password:
        logger.warning("SMTP not configured — skipping email notification")
        return False

    subject = f"Novo cadastro pendente: {new_username}"
    body = (
        f"Um novo usuário se registrou no Trends LATAM:\n\n"
        f"  Usuário: {new_username}\n"
        f"  Email: {new_email}\n\n"
        f"Acesse o app para aprovar ou rejeitar o cadastro."
    )
    message = f"Subject: {subject}\n\n{body}"

    try:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.starttls()
            server.login(user, password)
            server.sendmail(user, [admin_email], message.encode("utf-8"))
        return True
    except Exception as e:
        logger.warning(f"Failed to send email: {e}")
        return False
