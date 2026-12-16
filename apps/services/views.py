from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)

from .models import Service, ServiceCategory

from .serializers import (
    ServiceSerializer,
    ServiceAdminSerializer,
    ServiceCategorySerializer,
)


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