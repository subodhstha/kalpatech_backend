from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from shared.models import PublishableModel
from shared.content_validators import validate_image_size


class Project(PublishableModel):

    service = models.ForeignKey(
        "services.Service",
        on_delete=models.PROTECT,
        related_name="projects",
        null=True,
        blank=True,
    )

    title = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    description = CKEditor5Field(config_name="extends")

    categories = models.JSONField(
        default=list,
        blank=True,
    )

    highlights = models.JSONField(
        default=list,
        blank=True,
    )

    client_name = models.CharField(
        max_length=200,
        blank=True,
    )

    image = models.ImageField(
        upload_to="projects/",
        blank=True,
        validators=[validate_image_size],
    )

    image_alt = models.CharField(
        max_length=255,
        blank=True,
    )

    completion_date = models.DateField(
        null=True,
        blank=True,
    )

    project_url = models.URLField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title