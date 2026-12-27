import logging

from celery import shared_task

from apps.careers.models import JobApplication
from shared.emails import send_job_application_notifications

logger = logging.getLogger("app")


@shared_task
def send_job_application_emails(application_id: int):
    try:
        application = JobApplication.objects.select_related(
            "job"
        ).get(id=application_id)

        results = send_job_application_notifications(application)

        logger.info(
            "Application notification completed: id=%s results=%s",
            application_id,
            results,
        )

        return results

    except JobApplication.DoesNotExist:
        logger.warning("Application not found: id=%s", application_id)
        return None
        