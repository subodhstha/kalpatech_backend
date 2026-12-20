import re

from django.core.exceptions import ValidationError


_XSS_PATTERNS = re.compile(
    r"(<\s*script\b|<\s*/\s*script\s*>|javascript\s*:|vbscript\s*:|"
    r"data\s*:\s*text/html|<\s*iframe\b|<\s*object\b|<\s*embed\b|"
    r"\bon\w+\s*=)",
    re.IGNORECASE,
)


def validate_country_code(value):
    """Validate an international dialing code starting with '+' and 1-4 digits (max length 5)."""
    try:
        if not value:
            return
        if not re.fullmatch(r"\+[0-9]{1,4}", value):
            raise ValidationError("Enter a valid country code (e.g. +977).")
    except ValidationError:
        raise
    except (TypeError, AttributeError) as exc:
        raise ValidationError("Country code must be a valid string.") from exc


def validate_phone_number(value):
    """Validate a 10-digit phone number (without country code)."""
    try:
        if not value:
            return
        if not re.fullmatch(r"[0-9]{10}", value):
            raise ValidationError("Enter a valid 10-digit phone number.")
    except ValidationError:
        raise
    except (TypeError, AttributeError) as exc:
        raise ValidationError("Phone number must be a valid string.") from exc


def validate_message_length(value):
    """Ensure the message contains at least 10 non-whitespace characters."""
    try:
        if len(value.strip()) < 10:
            raise ValidationError("Message must contain at least 10 characters.")
    except ValidationError:
        raise
    except (TypeError, AttributeError) as exc:
        raise ValidationError("Message must be a valid string.") from exc


def validate_no_xss(value):
    """Reject strings containing script tags, event handlers, or dangerous URI schemes."""
    try:
        if not value:
            return
        if _XSS_PATTERNS.search(value):
            raise ValidationError("Input contains potentially unsafe HTML or script content.")
    except ValidationError:
        raise
    except (TypeError, AttributeError):
        return


def validate_safe_url(value):
    """Ensure URLs use only http or https schemes."""
    try:
        if not value:
            return
        lowered = value.strip().lower()
        if not (lowered.startswith("http://") or lowered.startswith("https://")):
            raise ValidationError("URL must start with http:// or https://.")
        if _XSS_PATTERNS.search(value):
            raise ValidationError("URL contains potentially unsafe content.")
    except ValidationError:
        raise
    except (TypeError, AttributeError) as exc:
        raise ValidationError("Enter a valid URL.") from exc
