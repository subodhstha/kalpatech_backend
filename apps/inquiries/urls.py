from django.urls import path

from .views import (
    InquiryCreateView,
    InquiryListView,
    InquiryDetailView,
)


urlpatterns = [

    # POST
    path(
        "inquiries/",
        InquiryCreateView.as_view(),
        name="inquiry-create",
    ),

    # GET - All inquiries
    path(
        "admin/inquiries/",
        InquiryListView.as_view(),
        name="inquiry-list",
    ),

    # GET, PUT, PATCH, DELETE
    path(
        "admin/inquiries/<uuid:pk>/",
        InquiryDetailView.as_view(),
        name="inquiry-detail",
    ),

]