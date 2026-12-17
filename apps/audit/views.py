from django.contrib.auth import get_user_model
from rest_framework import filters
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ReadOnlyModelViewSet

from apps.blogs.models import Blog
from apps.careers.models import Job, JobApplication
from apps.gallery.models import GalleryImage
from apps.inquiries.models import Inquiry
from apps.projects.models import Project
from apps.services.models import Service
from apps.team.models import TeamMember
from apps.testimonials.models import Testimonial

from shared.content_api import ContentPagination

from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminUser]
    pagination_class = ContentPagination
    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    search_fields = [
        "action",
        "model_label",
        "object_id",
        "actor__username",
    ]
    ordering_fields = [
        "created_at",
        "action",
        "model_label",
        "id",
    ]
    ordering = ["-created_at", "-id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params

        if action := params.get("action"):
            queryset = queryset.filter(action=action)
        if model_label := params.get("model_label"):
            queryset = queryset.filter(model_label=model_label)
        if actor := params.get("actor"):
            queryset = queryset.filter(actor_id=actor)
        if date_from := params.get("date_from"):
            queryset = queryset.filter(created_at__date__gte=date_from)
        if date_to := params.get("date_to"):
            queryset = queryset.filter(created_at__date__lte=date_to)

        return queryset


class AdminDashboardView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        User = get_user_model()
        recent_logs = AuditLog.objects.select_related("actor").order_by(
            "-created_at", "-id"
        )[:10]

        return Response(
            {
                "counts": {
                    "users": User.objects.count(),
                    "blogs": Blog.objects.count(),
                    "jobs": Job.objects.count(),
                    "job_applications": JobApplication.objects.count(),
                    "inquiries": Inquiry.objects.count(),
                    "projects": Project.objects.count(),
                    "services": Service.objects.count(),
                    "team": TeamMember.objects.count(),
                    "testimonials": Testimonial.objects.count(),
                    "gallery": GalleryImage.objects.count(),
                },
                "recent_audit_logs": AuditLogSerializer(
                    recent_logs, many=True
                ).data,
            }
        )
