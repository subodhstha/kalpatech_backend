from django.db import transaction

from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    RetrieveUpdateDestroyAPIView,
)

from rest_framework.permissions import (
    AllowAny,
    IsAdminUser,
)

from rest_framework import filters
from rest_framework.throttling import AnonRateThrottle
from shared.throttles import EmailRateThrottle

from apps.audit.services import record_admin_action
from .tasks import send_inquiry_emails
from shared.pagination import StandardPagination

from .models import Inquiry

from .serializers import (
    InquirySerializer,
    InquiryAdminSerializer,
)


class InquiryThrottle(AnonRateThrottle):
    scope = "inquiry"
    rate = "10/hour"


# POST API - Create an inquiry
class InquiryCreateView(CreateAPIView):

    queryset = Inquiry.objects.all()

    serializer_class = InquirySerializer

    permission_classes = [AllowAny]

    throttle_classes = [InquiryThrottle, EmailRateThrottle]

    def perform_create(self, serializer):
        instance = serializer.save()
        transaction.on_commit(lambda: send_inquiry_emails.delay(instance.id))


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


# GET / PATCH / PUT / DELETE API - Manage a specific inquiry
class InquiryDetailView(RetrieveUpdateDestroyAPIView):

    queryset = Inquiry.objects.all()

    serializer_class = InquiryAdminSerializer

    permission_classes = [IsAdminUser]

    @transaction.atomic
    def perform_update(self, serializer):
        instance = serializer.save()
        record_admin_action(
            request=self.request,
            action="update",
            instance=instance,
            changed_fields=serializer.validated_data.keys(),
        )

    @transaction.atomic
    def perform_destroy(self, instance):
        object_id = instance.pk
        model_label = instance._meta.label_lower
        instance.delete()
        record_admin_action(
            request=self.request,
            action="delete",
            model_label=model_label,
            object_id=object_id,
        )