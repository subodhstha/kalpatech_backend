import re

from django.core.exceptions import ValidationError


_XSS_PATTERNS = re.compile(
    r"(<\s*script\b|<\s*/\s*script\s*>|javascript\s*:|vbscript\s*:|"
    r"data\s*:\s*text/html|<\s*iframe\b|<\s*object\b|<\s*embed\b|"
    r"\bon\w+\s*=)",
    re.IGNORECASE,
)


def validate_phone_number(value):
    if not value:
        return
    if not re.fullmatch(r"\+?[0-9]{7,15}", value):
        raise ValidationError("Enter a valid phone number.")


def validate_message_length(value):
    if len(value.strip()) < 10:
        raise ValidationError("Message must contain at least 10 characters.")


def validate_no_xss(value):
    """Reject strings containing script tags, event handlers, or dangerous URI schemes."""
    if not value or not isinstance(value, str):
        return
    if _XSS_PATTERNS.search(value):
        raise ValidationError("Input contains potentially unsafe HTML or script content.")


def validate_safe_url(value):
    """Ensure URLs use only http or https schemes."""
    if not value:
        return
    lowered = value.strip().lower()
    if not (lowered.startswith("http://") or lowered.startswith("https://")):
        raise ValidationError("URL must start with http:// or https://.")
    if _XSS_PATTERNS.search(value):
        raise ValidationError("URL contains potentially unsafe content.")
