from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.files.storage import FileSystemStorage


def private_cv_storage():

    return FileSystemStorage(

        location=getattr(
            settings,
            "PRIVATE_UPLOAD_ROOT",
            Path(settings.BASE_DIR) / "private_uploads",
        ),

        file_permissions_mode=0o600,

        directory_permissions_mode=0o700,
    )


def cv_upload_path(instance, filename):

    return f"cv/{uuid4().hex}.pdf"