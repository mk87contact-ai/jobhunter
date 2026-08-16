import smtplib
import logging
import config
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger("notifications")

def is_configured():
    # Wymagane dane dla SMTP oraz klucz API (jako ogólny wskaźnik konfiguracji)
    return all([
        config.BREVO_SMTP_USER,
        config.BREVO_SMTP_PASSWORD,
        config.BREVO_SMTP_SERVER,
        config.BREVO_SMTP_PORT,
        config.BREVO_API_KEY
    ])

def send_email(to_email, subject, body):
    if not is_configured():
        logger.warning("Brevo SMTP/API not fully configured. Email not sent.")
        return False

    try:
        msg = MIMEMultipart()
        msg["From"] = config.BREVO_FROM_EMAIL
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        # Użycie SMTP z TLS
        with smtplib.SMTP(config.BREVO_SMTP_SERVER, config.BREVO_SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(config.BREVO_SMTP_USER, config.BREVO_SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except (smtplib.SMTPException, ConnectionError, TimeoutError) as e:
        logger.error(f"SMTP error during email transmission: {type(e).__name__}")
        return False

def send_followup_reminder(application_id):
    # Logika follow-up będzie zaimplementowana później
    logger.info(f"Follow-up reminder for application {application_id} (placeholder)")
    return False

def send_daily_report(to_email, report_text):
    return send_email(to_email, "JobHunter Daily Report", report_text)
