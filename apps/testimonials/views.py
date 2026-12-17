from shared.content_api import (
    AdminCRUDViewSet,
    PublicContentViewSet,
)

from .models import Testimonial

from .serializers import (
    TestimonialSerializer,
    TestimonialAdminSerializer,
)


class TestimonialViewSet(PublicContentViewSet):

    queryset = Testimonial.objects.all()

    serializer_class = TestimonialSerializer

    search_fields = [
        "client_name",
        "company",
        "message",
    ]

    ordering_fields = [
        "rating",
        "created_at",
    ]

    ordering = ["-created_at", "-id"]


class TestimonialAdminViewSet(AdminCRUDViewSet):

    queryset = Testimonial.objects.all()

    serializer_class = TestimonialAdminSerializer

    search_fields = [
        "client_name",
        "company",
        "message",
    ]

    ordering_fields = [
        "rating",
        "created_at",
        "updated_at",
    ]