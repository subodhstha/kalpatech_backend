import html
import logging
import re

from django.conf import settings
from django.core.mail import EmailMultiAlternatives, get_connection
from django.template.loader import render_to_string
from django.utils.html import strip_tags

logger = logging.getLogger("app")


def _format_plain_text(html_body: str) -> str:
    """Convert rendered HTML email into clean plain text."""
    text = strip_tags(html_body)
    text = html.unescape(text)
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _send_templated_email(
    *,
    subject: str,
    to_emails: list[str],
    template_name: str,
    context: dict,
    reply_to: list[str] | None = None,
    connection=None,
) -> bool:
    """Render an HTML template and send an email safely without raising on delivery failure."""
    recipients = [email.strip() for email in to_emails if email and email.strip()]
    if not recipients:
        return False

    try:
        html_body = render_to_string(template_name, context)
        text_body = _format_plain_text(html_body)
        message = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipients,
            reply_to=reply_to or [],
            connection=connection,
        )
        message.attach_alternative(html_body, "text/html")
        sent_count = message.send(fail_silently=False)
        if sent_count > 0:
            logger.info(
                "Sent email template=%s to=%s",
                template_name,
                recipients,
            )
        return sent_count > 0
    except Exception:
        logger.exception(
            "Failed to send email template=%s subject=%r to=%s",
            template_name,
            subject,
            recipients,
        )
        return False


def _format_phone(country_code: str, phone: str) -> str:
    parts = [part.strip() for part in (country_code or "", phone or "") if part and part.strip()]
    return " ".join(parts) if parts else "Not provided"


def send_inquiry_notifications(inquiry) -> tuple[bool, bool]:
    """Send company alert and user confirmation emails for a saved Inquiry."""
    if getattr(inquiry, "_notifications_sent", False):
        return (False, False)
    inquiry._notifications_sent = True

    company_email = getattr(settings, "COMPANY_NOTIFICATION_EMAIL", "").strip()
    phone_display = _format_phone(inquiry.country_code, inquiry.phone)
    services_list = inquiry.services if isinstance(inquiry.services, list) else []

    base_context = {
        "inquiry": inquiry,
        "phone_display": phone_display,
        "services_list": services_list,
        "company_name": "Kalpa Tech",
    }

    connection = None
    try:
        connection = get_connection(fail_silently=False)
        connection.open()
    except Exception:
        logger.exception("Failed to open SMTP connection for inquiry notifications")
        connection = None

    try:
        company_sent = _send_templated_email(
            subject=f"[Kalpa Tech] New Inquiry: {inquiry.subject or inquiry.name}",
            to_emails=[company_email] if company_email else [],
            template_name="emails/inquiry_company_notification.html",
            context=base_context,
            reply_to=[inquiry.email],
            connection=connection,
        )

        user_sent = _send_templated_email(
            subject="Thank you for contacting Kalpa Tech",
            to_emails=[inquiry.email],
            template_name="emails/inquiry_user_confirmation.html",
            context=base_context,
            reply_to=[company_email] if company_email else None,
            connection=connection,
        )
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass

    return (company_sent, user_sent)


def send_job_application_notifications(application) -> tuple[bool, bool]:
    """Send company alert and applicant confirmation emails for a saved JobApplication."""
    if getattr(application, "_notifications_sent", False):
        return (False, False)
    application._notifications_sent = True

    company_email = getattr(settings, "COMPANY_NOTIFICATION_EMAIL", "").strip()
    phone_display = _format_phone(application.country_code, application.phone)
    cv_name = application.cv.name.split("/")[-1] if application.cv else "Not uploaded"

    base_context = {
        "application": application,
        "job": application.job,
        "phone_display": phone_display,
        "cv_name": cv_name,
        "company_name": "Kalpa Tech",
    }

    connection = None
    try:
        connection = get_connection(fail_silently=False)
        connection.open()
    except Exception:
        logger.exception("Failed to open SMTP connection for job application notifications")
        connection = None

    try:
        company_sent = _send_templated_email(
            subject=f"[Kalpa Tech Careers] New Application for {application.job.title} - {application.full_name}",
            to_emails=[company_email] if company_email else [],
            template_name="emails/job_application_company_notification.html",
            context=base_context,
            reply_to=[application.email],
            connection=connection,
        )

        user_sent = _send_templated_email(
            subject=f"Application Received: {application.job.title} at Kalpa Tech",
            to_emails=[application.email],
            template_name="emails/job_application_user_confirmation.html",
            context=base_context,
            reply_to=[company_email] if company_email else None,
            connection=connection,
        )
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass

    return (company_sent, user_sent)


def send_admin_password_reset_email(user, reset_url: str) -> bool:
    """Send a single-use password reset link to an authorized administrator account."""
    if not user or not user.is_active or not user.is_staff or not user.email:
        return False

    return _send_templated_email(
        subject="Reset Your Kalpa Tech Admin Password",
        to_emails=[user.email],
        template_name="emails/admin_password_reset.html",
        context={
            "user": user,
            "reset_url": reset_url,
            "company_name": "Kalpa Tech",
        },
    )
