from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import AdminDashboardView, AuditLogViewSet


router = SimpleRouter()
router.register(
    "admin/audit-logs",
    AuditLogViewSet,
    basename="audit-logs",
)

urlpatterns = [
    path(
        "admin/dashboard/",
        AdminDashboardView.as_view(),
        name="admin-dashboard",
    ),
    *router.urls,
]
