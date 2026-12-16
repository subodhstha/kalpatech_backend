from django.db.models import Q

from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)

from .models import Project

from .serializers import (
    ProjectSerializer,
    ProjectAdminSerializer,
)


class ProjectViewSet(PublicContentViewSet):

    queryset = Project.objects.select_related(
        "service"
    )

    serializer_class = ProjectSerializer

    lookup_field = "slug"

    search_fields = [
        "title",
        "description",
        "client_name",
    ]

    ordering_fields = [
        "created_at",
        "completion_date",
        "id",
    ]

    ordering = ["-created_at", "-id"]

    def get_queryset(self):

        queryset = super().get_queryset()

        return queryset.filter(

            Q(service__isnull=True) |

            Q(service__is_published=True)

        )


class ProjectAdminViewSet(AdminCRUDViewSet):

    queryset = Project.objects.select_related(
        "service"
    )

    serializer_class = ProjectAdminSerializer

    search_fields = [
        "title",
        "client_name",
        "service__title",
    ]

    ordering_fields = [
        "created_at",
        "completion_date",
        "updated_at",
    ]