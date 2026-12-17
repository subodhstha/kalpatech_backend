from django.contrib.auth import get_user_model

from rest_framework.permissions import BasePermission

from shared.content_api import AdminCRUDViewSet

from .serializers import AccountSerializer


User = get_user_model()


class IsSuperuser(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        return bool(

            user.is_authenticated

            and user.is_active

            and user.is_superuser

        )


class AccountAdminViewSet(AdminCRUDViewSet):

    queryset = User.objects.filter(
        is_superuser=False
    )

    serializer_class = AccountSerializer

    permission_classes = [IsSuperuser]

    search_fields = [
        "username",
        "email",
        "first_name",
        "last_name",
    ]

    ordering_fields = [
        "id",
        "username",
        "date_joined",
    ]