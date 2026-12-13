
import re

from django.core.exceptions import ValidationError


def validate_phone_number(value):

    if not value:
        return

    if not re.fullmatch(r"\+?[0-9]{7,15}", value):
        raise ValidationError(
            "Enter a valid phone number."
        )


def validate_message_length(value):

    if len(value.strip()) < 10:
        raise ValidationError(
            "Message must contain at least 10 characters."
        )