from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from shared.validators import validate_no_xss


class XSSProtectedSerializerMixin:
    """Validates all string fields against XSS/script injection payloads."""

    xss_exempt_fields = frozenset({"password"})

    def validate(self, attrs):
        attrs = super().validate(attrs)
        errors = {}
        for field_name, value in attrs.items():
            if field_name in self.xss_exempt_fields:
                continue
            if isinstance(value, str):
                try:
                    validate_no_xss(value)
                except DjangoValidationError as exc:
                    errors[field_name] = exc.messages
        if errors:
            raise serializers.ValidationError(errors)
        return attrs
