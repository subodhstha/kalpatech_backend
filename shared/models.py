import uuid

from django.db import models


class BaseModel(models.Model):

    uid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        abstract = True


class PublishableModel(BaseModel):

    is_published = models.BooleanField(
        default=False
    )

    class Meta:
        abstract = True