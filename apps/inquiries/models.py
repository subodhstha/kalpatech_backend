from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from shared.models import BaseModel
from shared.validators import (
    validate_country_code,
    validate_phone_number,
    validate_message_length,
)


class Inquiry(BaseModel):

    class Status(models.TextChoices):

        NEW = "new", "New"

        CONTACTED = "contacted", "Contacted"

        IN_PROGRESS = "in_progress", "In Progress"

        RESOLVED = "resolved", "Resolved"

        CLOSED = "closed", "Closed"

    name = models.CharField(max_length=150)

    email = models.EmailField()

    country_code = models.CharField(
        max_length=5,
        blank=True,
        validators=[validate_country_code],
    )

    phone = models.CharField(
        max_length=10,
        blank=True,
        validators=[validate_phone_number],
    )

    subject = models.CharField(
        max_length=200,
        blank=True,
    )

    services = models.JSONField(
        default=list,
        blank=True,
    )

    message = CKEditor5Field(
        config_name="extends",
        validators=[validate_message_length],
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )

    class Meta:

        ordering = ["-created_at"]

        verbose_name_plural = "Inquiries"

    def __str__(self):

        return f"{self.name} - {self.subject}"