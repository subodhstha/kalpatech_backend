from rest_framework import filters
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny

from shared.views import BaseCRUDViewSet

from .models import Inquiry

from .serializers import (
    InquirySerializer,
    InquiryAdminSerializer,
)


class InquiryCreateView(CreateAPIView):

    queryset = Inquiry.objects.all()

    serializer_class = InquirySerializer

    permission_classes = [AllowAny]


class InquiryAdminViewSet(BaseCRUDViewSet):

    queryset = Inquiry.objects.all()

    serializer_class = InquiryAdminSerializer

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    search_fields = [
        "name",
        "email",
        "phone",
        "subject",
        "message",
    ]

    ordering_fields = [
        "created_at",
        "updated_at",
        "status",
        "name",
    ]

    ordering = ["-created_at"]

    def get_queryset(self):

        queryset = super().get_queryset()

        inquiry_status = self.request.query_params.get(
            "status"
        )

        if inquiry_status:
            queryset = queryset.filter(
                status=inquiry_status
            )

        return queryset