from django.db import models

from shared.models import PublishableModel
from shared.content_validators import validate_image_size


class TeamMember(PublishableModel):

    name = models.CharField(max_length=150)

    designation = models.CharField(max_length=150)

    biography = models.TextField(blank=True)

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