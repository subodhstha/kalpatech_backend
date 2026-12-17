from rest_framework.routers import SimpleRouter

from .views import AuditLogViewSet


router = SimpleRouter()
router.register(
    "admin/audit-logs",
    AuditLogViewSet,
    basename="audit-logs",
)

urlpatterns = router.urls
