from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from shared.content_validators import validate_image_size
from shared.models import BaseModel, PublishableModel


class BlogCategory(BaseModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Blog Categories"

    def __str__(self):
        return self.name


class Blog(PublishableModel):

    category = models.ForeignKey(
        BlogCategory,
        on_delete=models.PROTECT,
        related_name="blogs",
    )

    title = models.CharField(max_length=255)

    detail_title = models.CharField(
        max_length=255,
        blank=True,
    )

    highlight_word = models.CharField(
        max_length=100,
        blank=True,
    )

    slug = models.SlugField(unique=True)

    description = CKEditor5Field(config_name="extends")

    content = CKEditor5Field(config_name="extends")

    sections = models.JSONField(
        default=list,
        blank=True,
    )

    author = models.CharField(max_length=150)

    author_role = models.CharField(
        max_length=150,
        blank=True,
    )

    read_time = models.CharField(
        max_length=50,
        blank=True,
    )

    image = models.ImageField(
        upload_to="blogs/",
        blank=True,
        validators=[validate_image_size],
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title