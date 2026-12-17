from rest_framework.routers import SimpleRouter

from .views import (
    ProjectViewSet,
    ProjectAdminViewSet,
)


router = SimpleRouter()

router.register(
    "projects",
    ProjectViewSet,
    basename="projects-public",
)

router.register(
    "admin/projects",
    ProjectAdminViewSet,
    basename="projects-admin",
)

urlpatterns = router.urls