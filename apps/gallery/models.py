from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from shared.models import PublishableModel
from shared.content_validators import validate_image_size


class GalleryImage(PublishableModel):

    title = models.CharField(max_length=150)

    slug = models.SlugField(
        max_length=255,
        blank=True,
    )

    album = models.CharField(
        max_length=150,
        blank=True,
    )

    description = CKEditor5Field(config_name="extends", blank=True)

    image = models.ImageField(
        upload_to="gallery/",
        validators=[validate_image_size],
    )

    alt_text = models.CharField(max_length=255)

    display_order = models.PositiveIntegerField(
        default=0
    )

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.title