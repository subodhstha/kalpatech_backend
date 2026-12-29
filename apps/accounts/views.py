from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters

from rest_framework import status
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import APIView

from shared.content_api import AdminCRUDViewSet
from shared.emails import send_admin_password_reset_email

from .forms import (
    AdminForgotPasswordForm,
    AdminRegisterForm,
    AdminSetNewPasswordForm,
)
from .serializers import (
    AccountSerializer,
    AdminPasswordResetConfirmSerializer,
    AdminPasswordResetRequestSerializer,
)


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


def _send_reset_for_admin_email(request, email: str) -> None:
    """Send a reset link only if the email belongs to active staff admin account(s)."""
    admins = User.objects.filter(
        email__iexact=email.strip(),
        is_active=True,
        is_staff=True,
    )
    for user in admins:
        uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_path = reverse(
            "password_reset_confirm",
            kwargs={"uidb64": uidb64, "token": token},
        )
        reset_url = request.build_absolute_uri(reset_path)
        send_admin_password_reset_email(user, reset_url)


def _get_valid_admin_from_token(uidb64: str, token: str):
    """Return an active staff user only if uidb64 and token are valid."""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.filter(pk=uid).first()
    except (TypeError, ValueError, OverflowError):
        return None

    if (
        user is None
        or not user.is_active
        or not user.is_staff
        or not default_token_generator.check_token(user, token)
    ):
        return None
    return user


def admin_password_reset_view(request):
    if request.method == "POST":
        form = AdminForgotPasswordForm(request.POST)
        if form.is_valid():
            _send_reset_for_admin_email(request, form.cleaned_data["email"])
            return redirect("password_reset_done")
    else:
        form = AdminForgotPasswordForm()

    unfold_settings = getattr(settings, "UNFOLD", {})
    return render(
        request,
        "admin/password_reset_form.html",
        {
            "form": form,
            "title": "Forgot Password",
            "site_title": unfold_settings.get("SITE_TITLE", "Kalpa Tech Control Panel"),
        },
    )


def admin_password_reset_done_view(request):
    unfold_settings = getattr(settings, "UNFOLD", {})
    return render(
        request,
        "admin/password_reset_done.html",
        {
            "title": "Password Reset Sent",
            "site_title": unfold_settings.get("SITE_TITLE", "Kalpa Tech Control Panel"),
        },
    )


@sensitive_post_parameters()
@never_cache
def admin_password_reset_confirm_view(request, uidb64, token):
    user = _get_valid_admin_from_token(uidb64, token)
    validlink = user is not None

    if validlink and request.method == "POST":
        form = AdminSetNewPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            return redirect("password_reset_complete")
    elif validlink:
        form = AdminSetNewPasswordForm(user)
    else:
        form = None

    unfold_settings = getattr(settings, "UNFOLD", {})
    return render(
        request,
        "admin/password_reset_confirm.html",
        {
            "form": form,
            "validlink": validlink,
            "title": "Reset Password",
            "site_title": unfold_settings.get("SITE_TITLE", "Kalpa Tech Control Panel"),
        },
    )


def admin_password_reset_complete_view(request):
    unfold_settings = getattr(settings, "UNFOLD", {})
    return render(
        request,
        "admin/password_reset_complete.html",
        {
            "title": "Password Reset Complete",
            "site_title": unfold_settings.get("SITE_TITLE", "Kalpa Tech Control Panel"),
        },
    )


class AdminPasswordResetThrottle(AnonRateThrottle):
    scope = "admin_password_reset"
    rate = "5/hour"


class AdminPasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AdminPasswordResetThrottle]

    def post(self, request):
        serializer = AdminPasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        _send_reset_for_admin_email(request, serializer.validated_data["email"])
        return Response(
            {
                "detail": (
                    "If an active administrator account exists for that email address, "
                    "a password reset link has been sent."
                )
            },
            status=status.HTTP_200_OK,
        )


class AdminPasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [AdminPasswordResetThrottle]

    def post(self, request):
        serializer = AdminPasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )