from rest_framework import filters
from rest_framework.permissions import IsAdminUser
from rest_framework.viewsets import ReadOnlyModelViewSet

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
