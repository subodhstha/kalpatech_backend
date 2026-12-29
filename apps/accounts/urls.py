from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import (
    AccountAdminViewSet,
    AdminPasswordResetConfirmView,
    AdminPasswordResetRequestView,
)


router = SimpleRouter()

router.register(
    "admin/accounts",
    AccountAdminViewSet,
    basename="accounts-admin",
)

urlpatterns = [
    path(
        "admin/auth/password-reset/",
        AdminPasswordResetRequestView.as_view(),
        name="admin-api-password-reset",
    ),
    path(
        "admin/auth/password-reset/confirm/",
        AdminPasswordResetConfirmView.as_view(),
        name="admin-api-password-reset-confirm",
    ),
] + router.urls
