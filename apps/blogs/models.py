from django.db import models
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

    slug = models.SlugField(unique=True)

    description = models.TextField()

    content = models.TextField()

    author = models.CharField(max_length=150)

    image = models.ImageField(
        upload_to="blogs/",
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title