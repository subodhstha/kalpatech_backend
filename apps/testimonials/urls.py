from rest_framework.routers import SimpleRouter

from .views import (
    TestimonialViewSet,
    TestimonialAdminViewSet,
)


router = SimpleRouter()

router.register(
    "testimonials",
    TestimonialViewSet,
    basename="testimonials-public",
)

router.register(
    "admin/testimonials",
    TestimonialAdminViewSet,
    basename="testimonials-admin",
)

urlpatterns = router.urls