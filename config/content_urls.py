from django.urls import path, include


urlpatterns = [

    path("", include("apps.audit.urls")),

    path("", include("apps.blogs.urls")), 

    path("", include("apps.services.urls")),

    path("", include("apps.projects.urls")),

    path("", include("apps.careers.urls")),

    path("", include("apps.team.urls")),

    path("", include("apps.testimonials.urls")),

    path("", include("apps.gallery.urls")),

    path("", include("apps.accounts.urls")),

]