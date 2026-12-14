from rest_framework.viewsets import (
    ModelViewSet,
    ReadOnlyModelViewSet,
)

from rest_framework.permissions import AllowAny

from .permissions import IsStaffAdmin
from .pagination import StandardPagination


class BaseCRUDViewSet(ModelViewSet):
    permission_classes = [IsStaffAdmin]
    pagination_class = StandardPagination


class PublicContentViewSet(ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    pagination_class = StandardPagination

    def get_queryset(self):
        return super().get_queryset().filter(
            is_published=True
        )