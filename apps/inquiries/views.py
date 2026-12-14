from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    RetrieveAPIView,
)

from rest_framework.permissions import (
    AllowAny,
    IsAdminUser,
)

from rest_framework import filters

from shared.pagination import StandardPagination

from .models import Inquiry

from .serializers import (
    InquirySerializer,
    InquiryAdminSerializer,
)


# POST API - Create an inquiry
class InquiryCreateView(CreateAPIView):

    queryset = Inquiry.objects.all()

    serializer_class = InquirySerializer

    permission_classes = [AllowAny]


# GET API - Retrieve all inquiries
class InquiryListView(ListAPIView):

    queryset = Inquiry.objects.all()

    serializer_class = InquiryAdminSerializer

    permission_classes = [IsAdminUser]

    pagination_class = StandardPagination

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
        "name",
        "created_at",
        "updated_at",
        "status",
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


# GET API - Retrieve a specific inquiry
class InquiryDetailView(RetrieveAPIView):

    queryset = Inquiry.objects.all()

    serializer_class = InquiryAdminSerializer

    permission_classes = [IsAdminUser]