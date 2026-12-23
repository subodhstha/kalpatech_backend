import json
import re
import urllib.parse
import urllib.request

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin
from shared.validators import (
    validate_country_code,
    validate_phone_number,
    validate_safe_url,
)

from .models import Job, JobApplication


class JobSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = Job

        fields = [
            "id",
            "title",
            "slug",
            "department",
            "location",
            "employment_type",
            "description",
            "requirements",
            "responsibilities",
            "deadline",
            "created_at",
        ]

        read_only_fields = fields


class JobAdminSerializer(JobSerializer):

    class Meta(JobSerializer.Meta):

        fields = [
            *JobSerializer.Meta.fields,
            "is_published",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class JobApplicationSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):
    turnstile_token = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )

    class Meta:
        model = JobApplication

        fields = [
            "id",
            "job",
            "full_name",
            "email",
            "country_code",
            "phone",
            "location",
            "education_level",
            "college",
            "field_of_study",
            "graduation_year",
            "years_of_experience",
            "employment_status",
            "organization",
            "technologies",
            "portfolio_url",
            "github_url",
            "featured_project",
            "why_join",
            "about_yourself",
            "hope_to_learn",
            "cover_letter",
            "cv",
            "turnstile_token",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]

        extra_kwargs = {
            "cv": {
                "write_only": True,
            }
        }

    def validate_country_code(self, value):
        try:
            validate_country_code(value)
        except Exception as exc:
            raise serializers.ValidationError(exc.messages if hasattr(exc, "messages") else str(exc)) from exc
        return value

    def validate_phone(self, value):
        try:
            validate_phone_number(value)
        except Exception as exc:
            raise serializers.ValidationError(exc.messages if hasattr(exc, "messages") else str(exc)) from exc
        return value

    def validate_graduation_year(self, value):
        if value and not re.fullmatch(r"\d{4}", value.strip()):
            raise serializers.ValidationError("Enter a 4-digit graduation year.")
        return value.strip()

    def validate_portfolio_url(self, value):
        if value:
            try:
                validate_safe_url(value)
            except Exception as exc:
                raise serializers.ValidationError(exc.messages if hasattr(exc, "messages") else str(exc)) from exc
        return value

    def validate_github_url(self, value):
        if value:
            try:
                validate_safe_url(value)
            except Exception as exc:
                raise serializers.ValidationError(exc.messages if hasattr(exc, "messages") else str(exc)) from exc
        return value

    def _verify_turnstile(self, token):
        secret = getattr(settings, "TURNSTILE_SECRET_KEY", "")
        if not secret:
            return
        if not token:
            raise serializers.ValidationError(
                {"turnstile_token": "CAPTCHA verification is required."}
            )

        payload = urllib.parse.urlencode(
            {"secret": secret, "response": token}
        ).encode("utf-8")
        req = urllib.request.Request(
            settings.TURNSTILE_VERIFY_URL,
            data=payload,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            raise serializers.ValidationError(
                {"turnstile_token": "CAPTCHA verification failed. Please try again."}
            ) from exc

        if not result.get("success"):
            raise serializers.ValidationError(
                {"turnstile_token": "CAPTCHA verification failed. Please try again."}
            )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        turnstile_token = attrs.pop("turnstile_token", "")
        self._verify_turnstile(turnstile_token)

        job = attrs.get("job")
        email = attrs.get("email")
        if job and email and JobApplication.objects.filter(job=job, email__iexact=email).exists():
            raise serializers.ValidationError(
                {"email": "You have already applied for this job."}
            )
        return attrs

    def validate_job(self, job):

        if not job.is_published:

            raise serializers.ValidationError(
                "This job is not published."
            )

        elif job.deadline < timezone.localdate():

            raise serializers.ValidationError(
                "The application deadline has passed."
            )

        return job

    @transaction.atomic
    def create(self, validated_data):

        try:

            job = Job.objects.select_for_update().get(
                pk=validated_data["job"].pk
            )

        except Job.DoesNotExist as exc:

            raise serializers.ValidationError(
                {"job": "This job no longer exists."}
            ) from exc

        validated_data["job"] = self.validate_job(job)

        return super().create(validated_data)


class JobApplicationAdminSerializer(
    serializers.ModelSerializer
):

    has_cv = serializers.SerializerMethodField()

    class Meta:
        model = JobApplication

        fields = [
            "id",
            "job",
            "full_name",
            "email",
            "country_code",
            "phone",
            "location",
            "education_level",
            "college",
            "field_of_study",
            "graduation_year",
            "years_of_experience",
            "employment_status",
            "organization",
            "technologies",
            "portfolio_url",
            "github_url",
            "featured_project",
            "why_join",
            "about_yourself",
            "hope_to_learn",
            "cover_letter",
            "cv",
            "has_cv",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "has_cv",
        ]

        extra_kwargs = {
            "cv": {
                "write_only": True,
            }
        }

    def get_has_cv(self, obj) -> bool:

        return bool(obj.cv)