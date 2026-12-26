import logging

from celery import shared_task
from apps.inquiries.models import Inquiry
from apps.inquiries.services import send_inquiry_notifications

logger = logging.getLogger("app")


@shared_task
def send_inquiry_emails(inquiry_id: int):
    try:
        inquiry = Inquiry.objects.get(id=inquiry_id)

        return send_inquiry_notifications(inquiry)

    except Inquiry.DoesNotExist:
        logger.warning("Inquiry not found: %s", inquiry_id)
        return None