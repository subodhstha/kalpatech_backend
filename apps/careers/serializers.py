import json
import re
import unicodedata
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
    confirm_accurate = serializers.BooleanField(write_only=True, required=True)
    confirm_privacy = serializers.BooleanField(write_only=True, required=True)

    _HTML_OR_SCRIPT_RE = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>|javascript:", re.IGNORECASE)
    _EMOJI_RE = re.compile(
        r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F02F]+",
        re.UNICODE,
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
            "confirm_accurate",
            "confirm_privacy",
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

    def _reject_html_or_script(self, value, label):
        if self._HTML_OR_SCRIPT_RE.search(value):
            raise serializers.ValidationError(f"{label} must not contain HTML or script content.")

    def validate_full_name(self, value):
        trimmed = value.strip()
        if len(trimmed) < 2 or len(trimmed) > 50:
            raise serializers.ValidationError("Full Name must be between 2 and 50 characters.")
        self._reject_html_or_script(trimmed, "Full Name")
        if self._EMOJI_RE.search(trimmed):
            raise serializers.ValidationError("Full Name must not contain emojis.")
        for ch in trimmed:
            if ch in (" ", "-", "'", "\u2019"):
                continue
            if unicodedata.category(ch).startswith("L"):
                continue
            raise serializers.ValidationError(
                "Full Name may only contain letters, spaces, hyphens, and apostrophes."
            )
        return trimmed

    def validate_email(self, value):
        trimmed = value.strip()
        if len(trimmed) > 254 or ".." in trimmed or any(c.isspace() for c in trimmed):
            raise serializers.ValidationError("Please enter a valid email address.")
        return trimmed

    def validate_phone(self, value):
        trimmed = value.strip()
        if not re.fullmatch(r"\d{10}", trimmed):
            raise serializers.ValidationError("Phone number must contain exactly 10 digits.")
        return trimmed

    def validate_location(self, value):
        trimmed = value.strip()
        if len(trimmed) < 2 or len(trimmed) > 100:
            raise serializers.ValidationError("Location must be between 2 and 100 characters.")
        self._reject_html_or_script(trimmed, "Location")
        if self._EMOJI_RE.search(trimmed):
            raise serializers.ValidationError("Location must not contain emojis.")
        if not any(unicodedata.category(c).startswith("L") for c in trimmed):
            raise serializers.ValidationError("Please enter a valid location.")
        return trimmed

    def validate_education_level(self, value):
        trimmed = value.strip()
        if not trimmed or len(trimmed) > 100:
            raise serializers.ValidationError("Education level is required.")
        self._reject_html_or_script(trimmed, "Education level")
        return trimmed

    def validate_college(self, value):
        trimmed = value.strip()
        if len(trimmed) < 2 or len(trimmed) > 150:
            raise serializers.ValidationError("College / Institution must be between 2 and 150 characters.")
        self._reject_html_or_script(trimmed, "College / Institution")
        return trimmed

    def validate_field_of_study(self, value):
        trimmed = value.strip()
        if len(trimmed) < 2 or len(trimmed) > 100:
            raise serializers.ValidationError("Field of study must be between 2 and 100 characters.")
        self._reject_html_or_script(trimmed, "Field of study")
        return trimmed

    def validate_graduation_year(self, value):
        trimmed = (value or "").strip()
        if not re.fullmatch(r"\d{4}", trimmed):
            raise serializers.ValidationError("Enter a valid four-digit graduation year.")
        year = int(trimmed)
        max_year = timezone.localdate().year + 10
        if year < 1950 or year > max_year:
            raise serializers.ValidationError(
                f"Graduation year must be between 1950 and {max_year}."
            )
        return trimmed

    def validate_years_of_experience(self, value):
        trimmed = value.strip()
        if not trimmed or len(trimmed) > 50:
            raise serializers.ValidationError("Years of experience is required.")
        self._reject_html_or_script(trimmed, "Years of experience")
        return trimmed

    def validate_employment_status(self, value):
        trimmed = value.strip()
        if not trimmed or len(trimmed) > 100:
            raise serializers.ValidationError("Employment status is required.")
        self._reject_html_or_script(trimmed, "Employment status")
        return trimmed

    def validate_organization(self, value):
        trimmed = value.strip()
        if len(trimmed) > 150:
            raise serializers.ValidationError("Organization must not exceed 150 characters.")
        self._reject_html_or_script(trimmed, "Organization")
        return trimmed

    def validate_technologies(self, value):
        trimmed = value.strip()
        if not trimmed or len(trimmed) > 300:
            raise serializers.ValidationError("Technologies must be between 1 and 300 characters.")
        self._reject_html_or_script(trimmed, "Technologies")
        return trimmed

    def validate_portfolio_url(self, value):
        if value:
            if len(value) > 2048:
                raise serializers.ValidationError("Portfolio URL must not exceed 2048 characters.")
            try:
                validate_safe_url(value)
            except Exception as exc:
                raise serializers.ValidationError(exc.messages if hasattr(exc, "messages") else str(exc)) from exc
        return value

    def validate_github_url(self, value):
        if value:
            if len(value) > 2048:
                raise serializers.ValidationError("GitHub URL must not exceed 2048 characters.")
            try:
                validate_safe_url(value)
            except Exception as exc:
                raise serializers.ValidationError(exc.messages if hasattr(exc, "messages") else str(exc)) from exc
        return value

    def validate_featured_project(self, value):
        if value:
            trimmed = value.strip()
            if len(trimmed) > 2048:
                raise serializers.ValidationError("Featured project must not exceed 2048 characters.")
            self._reject_html_or_script(trimmed, "Featured project")
            return trimmed
        return value

    def _validate_word_range(self, value, label):
        trimmed = value.strip()
        self._reject_html_or_script(trimmed, label)
        words = len(trimmed.split()) if trimmed else 0
        if words < 20 or words > 150:
            raise serializers.ValidationError(
                f"Your response must contain between 20 and 150 words (currently {words} words)."
            )
        return trimmed

    def validate_why_join(self, value):
        return self._validate_word_range(value, "This response")

    def validate_about_yourself(self, value):
        return self._validate_word_range(value, "This response")

    def validate_hope_to_learn(self, value):
        return self._validate_word_range(value, "This response")

    def validate_confirm_accurate(self, value):
        if not value:
            raise serializers.ValidationError("Please confirm your information is accurate.")
        return value

    def validate_confirm_privacy(self, value):
        if not value:
            raise serializers.ValidationError("Please agree to the evaluation terms.")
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
        attrs.pop("confirm_accurate", None)
        attrs.pop("confirm_privacy", None)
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
        if not job.is_published or job.deadline < timezone.localdate():
            raise serializers.ValidationError(
                "This job is no longer accepting applications."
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