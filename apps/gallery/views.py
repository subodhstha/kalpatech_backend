from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)

from .models import GalleryImage

from .serializers import (
    GalleryImageSerializer,
    GalleryImageAdminSerializer,
)


class GalleryImageViewSet(PublicContentViewSet):

    queryset = GalleryImage.objects.all()

    serializer_class = GalleryImageSerializer

    search_fields = [
        "title",
        "description",
        "alt_text",
    ]

    ordering_fields = [
        "display_order",
        "created_at",
    ]

    ordering = ["display_order", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        album = self.request.query_params.get("album")
        if album:
            queryset = queryset.filter(album__iexact=album)
        slug = self.request.query_params.get("slug")
        if slug:
            queryset = queryset.filter(slug=slug)
        return queryset


class GalleryImageAdminViewSet(AdminCRUDViewSet):

    queryset = GalleryImage.objects.all()

    serializer_class = GalleryImageAdminSerializer

    search_fields = [
        "title",
        "description",
        "alt_text",
    ]

    ordering_fields = [
        "display_order",
        "created_at",
        "updated_at",
    ]

    ordering = ["display_order", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        album = self.request.query_params.get("album")
        if album:
            queryset = queryset.filter(album__iexact=album)
        slug = self.request.query_params.get("slug")
        if slug:
            queryset = queryset.filter(slug=slug)
        return queryset