from django.urls import path

from .views import (
    InquiryCreateView,
    InquiryListView,
    InquiryDetailView,
)


urlpatterns = [

    path(
        "inquiries/",
        InquiryCreateView.as_view(),
        name="inquiry-create",
    ),

    path(
        "admin/inquiries/",
        InquiryListView.as_view(),
        name="inquiry-list",
    ),

    path(
        "admin/inquiries/<int:pk>/",
        InquiryDetailView.as_view(),
        name="inquiry-detail",
    ),

]