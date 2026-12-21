from rest_framework.routers import SimpleRouter

from .views import (
    BlogViewSet,
    BlogCategoryViewSet,
    BlogAdminViewSet,
    BlogCategoryAdminViewSet,
)


router = SimpleRouter()

router.register(
    "blogs",
    BlogViewSet,
    basename="blogs-public",
)

router.register(
    "blog-categories",
    BlogCategoryViewSet,
    basename="blogs-category-public",
)

router.register(
    "admin/blogs",
    BlogAdminViewSet,
    basename="blogs-admin",
)

router.register(
    "admin/blog-categories",
    BlogCategoryAdminViewSet,
    basename="blogs-category-admin",
)

urlpatterns = router.urls