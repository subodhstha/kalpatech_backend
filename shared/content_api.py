from django.db.models import ProtectedError
from django.db import transaction

from rest_framework import filters, status
from rest_framework.permissions import (
    AllowAny,
    IsAdminUser,
    DjangoModelPermissions,
)
from rest_framework.response import Response
from rest_framework.viewsets import (
    ModelViewSet,
    ReadOnlyModelViewSet,
)
from rest_framework.pagination import PageNumberPagination

from apps.audit.services import record_admin_action


class ContentPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class StaffModelPermissions(DjangoModelPermissions):

    perms_map = {
        **DjangoModelPermissions.perms_map,

        "GET": [
            "%(app_label)s.view_%(model_name)s"
        ],

        "HEAD": [
            "%(app_label)s.view_%(model_name)s"
        ],
    }


class AdminCRUDViewSet(ModelViewSet):

    permission_classes = [
        IsAdminUser,
        StaffModelPermissions,
    ]

    pagination_class = ContentPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    ordering_fields = ["id"]
    ordering = ["-id"]

    @transaction.atomic
    def perform_create(self, serializer):
        instance = serializer.save()
        record_admin_action(
            request=self.request,
            action="create",
            instance=instance,
            changed_fields=serializer.validated_data.keys(),
        )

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

    def destroy(self, request, *args, **kwargs):

        try:
            return super().destroy(
                request,
                *args,
                **kwargs
            )

        except ProtectedError:

            return Response(
                {
                    "error": {
                        "code": "protected_resource",
                        "message": (
                            "This record cannot be deleted because "
                            "it is referenced by other records."
                        ),
                    }
                },
                status=status.HTTP_409_CONFLICT,
            )


class PublicContentViewSet(ReadOnlyModelViewSet):

    permission_classes = [AllowAny]

    pagination_class = ContentPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    ordering_fields = ["id"]
    ordering = ["-id"]

    def get_queryset(self):

        return super().get_queryset().filter(
            is_published=True
        )