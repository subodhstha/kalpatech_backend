from django.urls import path

from rest_framework.routers import SimpleRouter

from .views import (
    JobViewSet,
    JobAdminViewSet,
    JobApplicationCreateView,
    JobApplicationAdminViewSet,
)


router = SimpleRouter()

router.register(
    "jobs",
    JobViewSet,
    basename="jobs-public",
)

router.register(
    "admin/jobs",
    JobAdminViewSet,
    basename="jobs-admin",
)

router.register(
    "admin/job-applications",
    JobApplicationAdminViewSet,
    basename="job-applications-admin",
)


urlpatterns = [

    path(
        "job-applications/",
        JobApplicationCreateView.as_view(),
        name="job-application-create",
    ),

]

urlpatterns += router.urls