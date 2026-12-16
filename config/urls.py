from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


urlpatterns = [

    path("admin/", admin.site.urls),

    # Inquiry APIs
    path(
        "api/v1/",
        include("apps.inquiries.urls"),
    ),

    # Blog APIs
    path(
        "api/v1/",
        include("apps.blogs.urls"),
    
    ),
# Services APIs
    path(
        "api/v1/",
        include("apps.services.urls"),
    ),
    
# Projects APIs
    path(
        "api/v1/",
        include("apps.projects.urls"),
    ),

# Careers APIs
    path(
        "api/v1/",
        include("apps.careers.urls"),
    ),
    
# Team APIs
   path(
    "api/v1/",
    include("apps.team.urls"),
), 

#Testimonials APIs

path(
    "api/v1/",
    include("apps.testimonials.urls"),
),

#Gallery APIs
path(
    "api/v1/",
    include("apps.gallery.urls"),
),

#Accounts APIs
path(
    "api/v1/",
    include("apps.accounts.urls"),
),

#


    # OpenAPI schema
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    # Swagger documentation
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui",
    ),

    # API authentication
    path(
        "api-auth/",
        include("rest_framework.urls"),
    ),

]


if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )