from django.db.models import ProtectedError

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
                    "detail": (
                        "This record is referenced by "
                        "other records. Remove or "
                        "reassign those first."
                    )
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