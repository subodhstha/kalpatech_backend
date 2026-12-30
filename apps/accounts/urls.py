from rest_framework.routers import SimpleRouter

from .views import AccountAdminViewSet


router = SimpleRouter()

router.register(
    "admin/accounts",
    AccountAdminViewSet,
    basename="accounts-admin",
)

urlpatterns = router.urls
