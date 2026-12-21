from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ReadOnlyModelViewSet

from shared.content_api import (
    AdminCRUDViewSet,
    ContentPagination,
    PublicContentViewSet,
)

from .models import Blog, BlogCategory

from .serializers import (
    BlogSerializer,
    BlogAdminSerializer,
    BlogCategorySerializer,
)


class BlogCategoryViewSet(ReadOnlyModelViewSet):

    queryset = BlogCategory.objects.all().order_by("name", "id")

    serializer_class = BlogCategorySerializer

    permission_classes = [AllowAny]

    pagination_class = ContentPagination

    lookup_field = "slug"


class BlogViewSet(PublicContentViewSet):

    queryset = Blog.objects.select_related("category")

    serializer_class = BlogSerializer

    lookup_field = "slug"

    search_fields = [
        "title",
        "description",
        "author",
        "category__name",
    ]

    ordering_fields = ["id", "created_at"]

    ordering = ["-created_at", "-id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        category_slug = self.request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        return queryset


class BlogAdminViewSet(AdminCRUDViewSet):

    queryset = Blog.objects.select_related("category")

    serializer_class = BlogAdminSerializer

    search_fields = [
        "title",
        "author",
        "category__name",
    ]

    ordering_fields = [
        "id",
        "created_at",
        "updated_at",
    ]


class BlogCategoryAdminViewSet(AdminCRUDViewSet):

    queryset = BlogCategory.objects.all()

    serializer_class = BlogCategorySerializer

    search_fields = [
        "name",
        "slug",
    ]

    ordering_fields = ["name", "id"]
