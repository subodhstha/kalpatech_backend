from rest_framework.routers import SimpleRouter

from .views import (
    TeamMemberViewSet,
    TeamMemberAdminViewSet,
)


router = SimpleRouter()

router.register(
    "team",
    TeamMemberViewSet,
    basename="team-public",
)

router.register(
    "admin/team",
    TeamMemberAdminViewSet,
    basename="team-admin",
)

urlpatterns = router.urls