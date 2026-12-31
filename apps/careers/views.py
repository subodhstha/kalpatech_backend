from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.http import FileResponse

from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.throttling import AnonRateThrottle
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound

from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)
from shared.throttles import EmailRateThrottle
from apps.careers.tasks import send_job_application_emails

from .models import Job, JobApplication

from .serializers import (
    JobSerializer,
    JobAdminSerializer,
    JobApplicationSerializer,
    JobApplicationAdminSerializer,
)


class JobViewSet(PublicContentViewSet):

    queryset = Job.objects.all()

    serializer_class = JobSerializer

    lookup_field = "slug"

    search_fields = [
        "title",
        "department",
        "location",
    ]

    ordering_fields = [
        "created_at",
        "deadline",
    ]

    ordering = ["-created_at", "-id"]

    def get_queryset(self):

        queryset = super().get_queryset().filter(
            deadline__gte=timezone.localdate()
        )

        department = self.request.query_params.get("department")
        if department:
            queryset = queryset.filter(department__iexact=department)

        employment_type = self.request.query_params.get("employment_type")
        if employment_type:
            queryset = queryset.filter(employment_type__iexact=employment_type)

        return queryset


class JobAdminViewSet(AdminCRUDViewSet):

    queryset = Job.objects.all()

    serializer_class = JobAdminSerializer

    search_fields = [
        "title",
        "department",
        "location",
    ]

    ordering_fields = [
        "created_at",
        "deadline",
        "updated_at",
    ]


class ApplicationThrottle(AnonRateThrottle):
    """Rate-limit job applications by client IP, respecting only trusted proxies."""

    scope = "job_application"

    def get_ident(self, request):
        remote_addr = request.META.get("REMOTE_ADDR", "")
        trusted_proxies = getattr(settings, "TRUSTED_PROXIES", [])

        if remote_addr and remote_addr in trusted_proxies:
            xff = request.META.get("HTTP_X_FORWARDED_FOR", "")
            if xff:
                ips = [ip.strip() for ip in xff.split(",") if ip.strip()]
                for ip in reversed(ips):
                    if ip not in trusted_proxies:
                        return ip
                if ips:
                    return ips[0]

        return remote_addr or super().get_ident(request)


class JobApplicationCreateView(CreateAPIView):

    queryset = JobApplication.objects.all()

    serializer_class = JobApplicationSerializer

    authentication_classes = []

    permission_classes = [AllowAny]

    throttle_classes = [ApplicationThrottle, EmailRateThrottle]

    def perform_create(self, serializer):
        instance = serializer.save()

        transaction.on_commit(
            lambda: send_job_application_emails.delay(instance.id)
        )


class JobApplicationAdminViewSet(AdminCRUDViewSet):

    queryset = JobApplication.objects.select_related(
        "job"
    )

    serializer_class = JobApplicationAdminSerializer

    search_fields = [
        "full_name",
        "email",
        "job__title",
    ]

    ordering_fields = [
        "created_at",
        "updated_at",
    ]

    @action(
        detail=True,
        methods=["get"],
        url_path="cv",
    )
    def download_cv(self, request, pk=None):

        application = self.get_object()

        if not application.cv:

            raise NotFound("CV not found.")

        try:

            file = application.cv.open("rb")

        except (FileNotFoundError, OSError) as exc:

            raise NotFound(
                "CV not found."
            ) from exc

        response = FileResponse(
            file,
            as_attachment=True,
            filename="cv.pdf",
            content_type="application/pdf",
        )

        response["Cache-Control"] = "private, no-store"

        response["X-Content-Type-Options"] = "nosniff"

        return response