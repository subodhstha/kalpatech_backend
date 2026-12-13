from rest_framework.viewsets import ModelViewSet

from .permissions import IsStaffAdmin
from .pagination import StandardPagination


class BaseCRUDViewSet(ModelViewSet):

    permission_classes = [IsStaffAdmin]

    pagination_class = StandardPagination