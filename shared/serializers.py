from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from shared.validators import validate_no_xss


def _check_nested_xss(value):
    """Recursively validate strings, lists, and dicts for XSS payloads."""
    if isinstance(value, str):
        validate_no_xss(value)
    elif isinstance(value, list):
        for item in value:
            _check_nested_xss(item)
    elif isinstance(value, dict):
        for item in value.values():
            _check_nested_xss(item)


class XSSProtectedSerializerMixin:
    """Validates all string and nested JSON fields against XSS/script injection payloads."""

    xss_exempt_fields = frozenset({"password"})

    def validate(self, attrs):
        attrs = super().validate(attrs)
        errors = {}
        for field_name, value in attrs.items():
            if field_name in self.xss_exempt_fields:
                continue
            try:
                _check_nested_xss(value)
            except DjangoValidationError as exc:
                errors[field_name] = exc.messages
        if errors:
            raise serializers.ValidationError(errors)
        return attrs
