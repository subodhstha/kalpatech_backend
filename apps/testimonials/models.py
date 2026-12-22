from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
)

from shared.models import PublishableModel
from shared.content_validators import validate_image_size


class Testimonial(PublishableModel):

    client_name = models.CharField(max_length=150)

    company = models.CharField(
        max_length=150,
        blank=True,
    )

    designation = models.CharField(
        max_length=150,
        blank=True,
    )

    message = CKEditor5Field(config_name="extends")

    rating = models.PositiveSmallIntegerField(

        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],

    )

    image = models.ImageField(
        upload_to="testimonials/",
        blank=True,
        validators=[validate_image_size],
    )

    class Meta:

        ordering = ["-created_at"]

        constraints = [

            models.CheckConstraint(

                condition=models.Q(
                    rating__gte=1,
                    rating__lte=5,
                ),

                name="testimonial_rating_1_5",

            )

        ]

    def __str__(self):
        return self.client_name