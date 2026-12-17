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
