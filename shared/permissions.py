from rest_framework.permissions import IsAdminUser


class IsStaffAdmin(IsAdminUser):

    def has_permission(self, request, view):

        return (
            super().has_permission(request, view)
            and request.user.is_active
        )