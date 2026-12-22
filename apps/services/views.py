from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from shared.content_api import (
    AdminCRUDViewSet,
    ContentPagination,
    PublicContentViewSet,
)

from .models import Service, ServiceCategory

from .serializers import (
    ServiceSerializer,
    ServiceAdminSerializer,
    ServiceCategorySerializer,
)


class ServiceCategoryViewSet(ReadOnlyModelViewSet):

    queryset = ServiceCategory.objects.all().order_by("name", "id")

    serializer_class = ServiceCategorySerializer

    permission_classes = [AllowAny]

    pagination_class = ContentPagination

    lookup_field = "slug"


class ServiceViewSet(PublicContentViewSet):

    queryset = Service.objects.select_related(
        "category"
    )

    serializer_class = ServiceSerializer

    lookup_field = "slug"

    search_fields = [
        "title",
        "description",
        "category__name",
    ]

    ordering_fields = [
        "created_at",
        "display_order",
        "id",
    ]

    ordering = ["display_order", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        category_slug = self.request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset


class ServiceAdminViewSet(AdminCRUDViewSet):

    queryset = Service.objects.select_related(
        "category"
    )

    serializer_class = ServiceAdminSerializer

    search_fields = [
        "title",
        "description",
        "category__name",
    ]

    ordering_fields = [
        "created_at",
        "updated_at",
        "display_order",
    ]

    ordering = ["display_order", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        category_slug = self.request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset


class ServiceCategoryAdminViewSet(AdminCRUDViewSet):

    queryset = ServiceCategory.objects.all()

    serializer_class = ServiceCategorySerializer

    search_fields = [
        "name",
        "slug",
    ]

    ordering_fields = [
        "name",
        "id",
    ]