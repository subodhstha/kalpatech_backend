import uuid

from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from shared.models import BaseModel, PublishableModel

from shared.content_validators import validate_cv
from shared.validators import validate_country_code, validate_phone_number

from shared.private_storage import (
    private_cv_storage,
    cv_upload_path,
)


class Job(PublishableModel):

    uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    title = models.CharField(max_length=255)

    slug = models.SlugField(
        max_length=255,
        unique=True,
    )

    department = models.CharField(max_length=150)

    location = models.CharField(max_length=150)

    employment_type = models.CharField(max_length=100)

    description = CKEditor5Field(config_name="extends")

    requirements = CKEditor5Field(config_name="extends")

    responsibilities = CKEditor5Field(config_name="extends")

    deadline = models.DateField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class JobApplication(BaseModel):

    uid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    class Status(models.TextChoices):

        NEW = "new", "New"

        CONTACTED = "contacted", "Contacted"

        SHORTLISTED = "shortlisted", "Shortlisted"

        INTERVIEW_SCHEDULED = "interview_scheduled", "Interview Scheduled"

        SELECTED = "selected", "Selected"

        REJECTED = "rejected", "Rejected"

    job = models.ForeignKey(
        Job,
        on_delete=models.PROTECT,
        related_name="applications",
    )

    full_name = models.CharField(max_length=150)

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

    location = models.CharField(
        max_length=150,
        blank=True,
    )

    education_level = models.CharField(
        max_length=100,
        blank=True,
    )

    college = models.CharField(
        max_length=200,
        blank=True,
    )

    field_of_study = models.CharField(
        max_length=150,
        blank=True,
    )

    graduation_year = models.CharField(
        max_length=4,
        blank=True,
    )

    years_of_experience = models.CharField(
        max_length=50,
        blank=True,
    )

    employment_status = models.CharField(
        max_length=100,
        blank=True,
    )

    organization = models.CharField(
        max_length=200,
        blank=True,
    )

    technologies = CKEditor5Field(
        config_name="extends",
        blank=True,
    )

    portfolio_url = models.URLField(
        blank=True,
    )

    github_url = models.URLField(
        blank=True,
    )

    featured_project = models.CharField(
        max_length=200,
        blank=True,
    )

    why_join = CKEditor5Field(
        config_name="extends",
        blank=True,
    )

    about_yourself = CKEditor5Field(
        config_name="extends",
        blank=True,
    )

    hope_to_learn = CKEditor5Field(
        config_name="extends",
        blank=True,
    )

    cover_letter = CKEditor5Field(
        config_name="extends",
        blank=True,
        max_length=10000,
    )

    cv = models.FileField(
        storage=private_cv_storage,
        upload_to=cv_upload_path,
        validators=[validate_cv],
    )

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.NEW,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} - {self.job}"