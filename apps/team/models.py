from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from shared.models import PublishableModel
from shared.content_validators import validate_image_size


class TeamMember(PublishableModel):

    name = models.CharField(max_length=150)

    designation = models.CharField(max_length=150)

    biography = CKEditor5Field(config_name="extends", blank=True)

    image = models.ImageField(
        upload_to="team/",
        blank=True,
        validators=[validate_image_size],
    )

    linkedin_url = models.URLField(blank=True)

    display_order = models.PositiveIntegerField(
        default=0
    )

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.name