from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin

from .models import Inquiry


class InquirySerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Inquiry
        fields = [
            "id",
            "name",
            "email",
            "country_code",
            "phone",
            "subject",
            "message",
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

    def validate_subject(self, value):
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise serializers.ValidationError("Subject must contain at least 3 characters.")
        return cleaned

    def validate_message(self, value):
        if len(value.strip()) < 10:
            raise serializers.ValidationError(
                "Message must contain at least 10 characters."
            )
        return value


class InquiryAdminSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):
    ALLOWED_TRANSITIONS = {
        Inquiry.Status.NEW: {Inquiry.Status.NEW, Inquiry.Status.IN_PROGRESS, Inquiry.Status.RESOLVED},
        Inquiry.Status.IN_PROGRESS: {Inquiry.Status.NEW, Inquiry.Status.IN_PROGRESS, Inquiry.Status.RESOLVED},
        Inquiry.Status.RESOLVED: {Inquiry.Status.RESOLVED, Inquiry.Status.IN_PROGRESS},
    }
    class Meta:
        model = Inquiry
        fields = [
            "id",
            "name",
            "email",
            "country_code",
            "phone",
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
