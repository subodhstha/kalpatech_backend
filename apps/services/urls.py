from rest_framework.routers import SimpleRouter

from .views import (
    ServiceViewSet,
    ServiceAdminViewSet,
    ServiceCategoryAdminViewSet,
)


router = SimpleRouter()

router.register(
    "services",
    ServiceViewSet,
    basename="services-public",
)

router.register(
    "admin/services",
    ServiceAdminViewSet,
    basename="services-admin",
)

router.register(
    "admin/service-categories",
    ServiceCategoryAdminViewSet,
    basename="services-category-admin",
)

urlpatterns = router.urls