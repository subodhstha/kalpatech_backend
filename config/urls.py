from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from apps.accounts.views import admin_register_view

from config.views import root_landing


urlpatterns = [

    # Backend Root Landing Page
    path(
        "",
        root_landing,
        name="root-landing",
    ),

    # Admin self-registration
    path(
        "admin/register/",
        admin_register_view,
        name="admin-register",
    ),

    # Django Admin
    path(
        "admin/",
        admin.site.urls,
    ),

    # Existing Inquiry APIs
    path(
        "api/v1/",
        include("apps.inquiries.urls"),
    ),

    # All other application APIs
    path(
        "api/v1/",
        include("config.content_urls"),
    ),

    # OpenAPI schema
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    # Swagger API Documentation
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui",
    ),

    # Django REST Framework Authentication
    path(
        "api-auth/",
        include("rest_framework.urls"),
    ),

    # CKEditor 5 file uploads
    path(
        "ckeditor5/",
        include("django_ckeditor_5.urls"),
    ),

]


if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

handler404 = "shared.exceptions.custom_404_handler"
handler500 = "shared.exceptions.custom_500_handler"