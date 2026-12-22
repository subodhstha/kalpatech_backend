from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from PIL import Image, UnidentifiedImageError


ALLOWED_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp", "gif"]
ALLOWED_IMAGE_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
}
MAX_IMAGE_SIZE = 5 * 1024 * 1024
MAX_CV_SIZE = 5 * 1024 * 1024


def validate_image_size(file):
    if file.size >= MAX_IMAGE_SIZE:
        raise ValidationError("Image must be less than 5 MB.")


def validate_image_file(file):
    """Validate image extension, MIME type, size, and actual image binary content."""
    FileExtensionValidator(ALLOWED_IMAGE_EXTENSIONS)(file)
    validate_image_size(file)

    content_type = getattr(file, "content_type", None)
    if content_type and content_type.lower() not in ALLOWED_IMAGE_CONTENT_TYPES:
        raise ValidationError("Unsupported image MIME type.")

    position = file.tell()
    try:
        file.seek(0)
        with Image.open(file) as img:
            img.verify()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValidationError("Upload a valid image file.") from exc
    finally:
        file.seek(position)


def validate_cv(file):
    """Validate PDF CV extension, MIME type, size, and magic bytes."""
    FileExtensionValidator(["pdf"])(file)

    if file.size > MAX_CV_SIZE:
        raise ValidationError("CV must not exceed 5 MB.")

    content_type = getattr(file, "content_type", None)
    if content_type and content_type.lower() not in ("application/pdf", "application/x-pdf"):
        raise ValidationError("Unsupported CV MIME type. Upload a PDF file.")

    position = file.tell()
    try:
        file.seek(0)
        if file.read(5) != b"%PDF-":
            raise ValidationError("Upload a valid PDF file.")
    finally:
        file.seek(position)
