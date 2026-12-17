from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)

from .models import Blog, BlogCategory

from .serializers import (
    BlogSerializer,
    BlogAdminSerializer,
    BlogCategorySerializer,
)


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
