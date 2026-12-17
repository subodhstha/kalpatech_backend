from rest_framework.routers import SimpleRouter

from .views import (
    GalleryImageViewSet,
    GalleryImageAdminViewSet,
)


router = SimpleRouter()

router.register(
    "gallery",
    GalleryImageViewSet,
    basename="gallery-public",
)

router.register(
    "admin/gallery",
    GalleryImageAdminViewSet,
    basename="gallery-admin",
)

urlpatterns = router.urls