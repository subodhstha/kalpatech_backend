from django.core.exceptions import ValidationError

from django.core.validators import (
    FileExtensionValidator
)


def validate_image_size(file):

    max_size = 5 * 1024 * 1024

    if file.size > max_size:

        raise ValidationError(
            "Image must not exceed 5 MB."
        )


def validate_cv(file):

    FileExtensionValidator(["pdf"])(file)

    max_size = 5 * 1024 * 1024

    if file.size > max_size:

        raise ValidationError(
            "CV must not exceed 5 MB."
        )

    position = file.tell()

    try:

        file.seek(0)

        if file.read(5) != b"%PDF-":

            raise ValidationError(
                "Upload a valid PDF file."
            )

    finally:

        file.seek(position)