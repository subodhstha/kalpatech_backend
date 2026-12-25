import urllib.request

from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin
from shared.turnstile import verify_turnstile_token
from shared.validators import validate_no_xss

from .models import Inquiry


class InquirySerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):
    services = serializers.ListField(
        child=serializers.CharField(max_length=100),
        required=False,
        default=list,
    )
    subject = serializers.CharField(
        max_length=200,
        required=False,
        allow_blank=True,
        default="",
    )
    turnstile_token = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )

    class Meta:
        model = Inquiry
        fields = [
            "id",
            "name",
            "email",
            "country_code",
            "phone",
            "services",
            "subject",
            "message",
            "turnstile_token",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
        ]

    def validate_name(self, value):
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise serializers.ValidationError("Name must contain at least 2 characters.")
        return cleaned

    def validate_services(self, value):
        if len(value) > 20:
            raise serializers.ValidationError("Select at most 20 services.")
        cleaned = []
        for item in value:
            text = item.strip()
            if not text:
                continue
            validate_no_xss(text)
            cleaned.append(text)
        return cleaned

    def validate_subject(self, value):
        cleaned = value.strip()
        if cleaned and len(cleaned) < 3:
            raise serializers.ValidationError("Subject must contain at least 3 characters.")
        return cleaned

    def validate_message(self, value):
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise serializers.ValidationError(
                "Message must contain at least 10 characters."
            )
        if len(cleaned) > 3000:
            raise serializers.ValidationError(
                "Message cannot exceed 3000 characters."
            )
        return value

    def validate(self, attrs):
        attrs = super().validate(attrs)
        turnstile_token = attrs.pop("turnstile_token", "")
        verify_turnstile_token(turnstile_token, urlopen_fn=urllib.request.urlopen)

        subject = (attrs.get("subject") or "").strip()
        services = attrs.get("services") or []
        if not subject:
            attrs["subject"] = (
                ", ".join(services)[:200] if services else "General Inquiry"
            )
        return attrs


class InquiryAdminSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):
    ALLOWED_TRANSITIONS = {
        Inquiry.Status.NEW: {
            Inquiry.Status.NEW,
            Inquiry.Status.CONTACTED,
            Inquiry.Status.IN_PROGRESS,
            Inquiry.Status.RESOLVED,
            Inquiry.Status.CLOSED,
        },
        Inquiry.Status.CONTACTED: {
            Inquiry.Status.NEW,
            Inquiry.Status.CONTACTED,
            Inquiry.Status.IN_PROGRESS,
            Inquiry.Status.RESOLVED,
            Inquiry.Status.CLOSED,
        },
        Inquiry.Status.IN_PROGRESS: {
            Inquiry.Status.NEW,
            Inquiry.Status.CONTACTED,
            Inquiry.Status.IN_PROGRESS,
            Inquiry.Status.RESOLVED,
            Inquiry.Status.CLOSED,
        },
        Inquiry.Status.RESOLVED: {
            Inquiry.Status.CONTACTED,
            Inquiry.Status.IN_PROGRESS,
            Inquiry.Status.RESOLVED,
            Inquiry.Status.CLOSED,
        },
        Inquiry.Status.CLOSED: {
            Inquiry.Status.IN_PROGRESS,
            Inquiry.Status.RESOLVED,
            Inquiry.Status.CLOSED,
        },
    }
    class Meta:
        model = Inquiry
        fields = [
            "id",
            "name",
            "email",
            "country_code",
            "phone",
            "services",
            "subject",
            "message",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def validate_status(self, value):
        if self.instance is not None:
            allowed = self.ALLOWED_TRANSITIONS.get(self.instance.status, set())
            if value not in allowed:
                raise serializers.ValidationError(
                    f"Cannot transition inquiry status from '{self.instance.status}' to '{value}'."
                )
        return value
