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
    """Validate PDF CV extension, MIME type, size, magic bytes, and EOF marker."""
    FileExtensionValidator(
        ["pdf"],
        message="Only valid PDF files up to 5 MB are accepted.",
    )(file)

    if file.size == 0 or file.size > MAX_CV_SIZE:
        raise ValidationError("Only valid PDF files up to 5 MB are accepted.")

    content_type = getattr(file, "content_type", None)
    if content_type and content_type.lower() not in ("application/pdf", "application/x-pdf"):
        raise ValidationError("Only valid PDF files up to 5 MB are accepted.")

    position = file.tell()
    try:
        file.seek(0)
        header = file.read(5)
        if header != b"%PDF-":
            raise ValidationError("The uploaded file is not a valid PDF.")
        # Check for %%EOF marker near the end of the file to reject truncated/corrupted PDFs
        tail_offset = max(0, file.size - 1024)
        file.seek(tail_offset)
        tail = file.read()
        if b"%%EOF" not in tail:
            raise ValidationError("The uploaded file is not a valid PDF.")
    finally:
        file.seek(position)
