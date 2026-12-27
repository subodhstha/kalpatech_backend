import logging

from celery import shared_task
from apps.inquiries.models import Inquiry
from shared.emails import send_inquiry_notifications

logger = logging.getLogger("app")


@shared_task
def send_inquiry_emails(inquiry_id: int):
    try:
        inquiry = Inquiry.objects.get(id=inquiry_id)

        results = send_inquiry_notifications(inquiry)

        logger.info(
            "Inquiry notification completed: id=%s results=%s",
            inquiry_id,
            results,
        )

        return results

    except Inquiry.DoesNotExist:
        logger.warning("Inquiry not found: id=%s", inquiry_id)
        return None