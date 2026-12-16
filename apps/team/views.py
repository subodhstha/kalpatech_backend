from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)

from .models import TeamMember

from .serializers import (
    TeamMemberSerializer,
    TeamMemberAdminSerializer,
)


class TeamMemberViewSet(PublicContentViewSet):

    queryset = TeamMember.objects.all()

    serializer_class = TeamMemberSerializer

    search_fields = [
        "name",
        "designation",
    ]

    ordering_fields = [
        "display_order",
        "created_at",
    ]

    ordering = [
        "display_order",
        "id",
    ]


class TeamMemberAdminViewSet(AdminCRUDViewSet):

    queryset = TeamMember.objects.all()

    serializer_class = TeamMemberAdminSerializer

    search_fields = [
        "name",
        "designation",
    ]

    ordering_fields = [
        "display_order",
        "created_at",
        "updated_at",
    ]

    ordering = [
        "display_order",
        "id",
    ]
