from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render

from rest_framework.permissions import BasePermission

from shared.content_api import AdminCRUDViewSet

from .forms import AdminRegisterForm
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


def admin_register_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("/admin/")

    if request.method == "POST":
        form = AdminRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Account created successfully. An administrator must enable Staff status in Staff Accounts before you can log in.",
            )
            return redirect("admin:login")
    else:
        form = AdminRegisterForm()

    unfold_settings = getattr(settings, "UNFOLD", {})
    return render(
        request,
        "admin/register.html",
        {
            "form": form,
            "title": "Create Account",
            "site_title": unfold_settings.get("SITE_TITLE", "Kalpa Tech Control Panel"),
        },
    )