from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from shared.models import BaseModel, PublishableModel
from shared.content_validators import validate_image_size


class ServiceCategory(BaseModel):

    name = models.CharField(max_length=100)

    slug = models.SlugField(
        max_length=100,
        unique=True,
    )

    class Meta:
        verbose_name_plural = "Service Categories"

    def __str__(self):
        return self.name


class Service(PublishableModel):

    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.PROTECT,
        related_name="services",
    )

    title = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    description = CKEditor5Field(config_name="extends")

    tagline = models.CharField(
        max_length=255,
        blank=True,
    )

    content = CKEditor5Field(config_name="extends", blank=True)

    features = models.JSONField(
        default=list,
        blank=True,
    )

    tech_stack = models.JSONField(
        default=list,
        blank=True,
    )

    process_steps = models.JSONField(
        default=list,
        blank=True,
    )

    faqs = models.JSONField(
        default=list,
        blank=True,
    )

    image = models.ImageField(
        upload_to="services/",
        blank=True,
        validators=[validate_image_size],
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.title