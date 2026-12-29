
import os

from django.contrib import admin
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin

from .models import Job, JobApplication


@admin.register(Job)
class JobAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "title",
        "department",
        "location",
        "deadline",
        "is_published",
    )

    list_filter = (
        "department",
        "employment_type",
        "is_published",
    )

    search_fields = (
        "title",
        "department",
        "location",
    )

    prepopulated_fields = {
        "slug": ("title",)
    }

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Job Details",
            {
                "fields": (
                    "title",
                    "slug",
                    "department",
                    "location",
                    "employment_type",
                    "deadline",
                ),
            },
        ),
        (
            "Description & Visibility",
            {
                "fields": (
                    "description",
                    "requirements",
                    "responsibilities",
                    "is_published",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )


@admin.register(JobApplication)
class JobApplicationAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "full_name",
        "job",
        "email",
        "status",
        "cv_download_link",
        "created_at",
    )

    list_filter = (
        "status",
        "job",
    )

    list_editable = (
        "status",
    )

    search_fields = (
        "full_name",
        "email",
    )

    readonly_fields = (
        "cv_download_link",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Applicant & Job",
            {
                "fields": (
                    "job",
                    "full_name",
                    "email",
                    "country_code",
                    "phone",
                    "location",
                    "status",
                    "cv_download_link",
                ),
            },
        ),
        (
            "Education",
            {
                "fields": (
                    "education_level",
                    "college",
                    "field_of_study",
                    "graduation_year",
                ),
            },
        ),
        (
            "Work Experience & Portfolio",
            {
                "fields": (
                    "years_of_experience",
                    "employment_status",
                    "organization",
                    "technologies",
                    "portfolio_url",
                    "github_url",
                    "featured_project",
                ),
            },
        ),
        (
            "Candidate Responses",
            {
                "fields": (
                    "why_join",
                    "about_yourself",
                    "hope_to_learn",
                    "cover_letter",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

    exclude = ("cv",)

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                "<uuid:object_id>/cv/",
                self.admin_site.admin_view(self.download_cv_view),
                name="careers_jobapplication_cv_download",
            ),
        ]

        return custom_urls + urls

    def download_cv_view(self, request, object_id):
        application = get_object_or_404(
            JobApplication,
            pk=object_id,
        )

        if not application.cv:
            raise Http404("CV not found.")

        try:
            file_handle = application.cv.open("rb")
        except FileNotFoundError as exc:
            raise Http404(
                "CV file is missing from storage."
            ) from exc

        filename = os.path.basename(application.cv.name)

        return FileResponse(
            file_handle,
            as_attachment=True,
            filename=filename,
        )

    @admin.display(description="CV")
    def cv_download_link(self, obj):
        if not obj or not obj.pk or not obj.cv:
            return "No CV uploaded"

        url = reverse(
            "admin:careers_jobapplication_cv_download",
            args=[obj.pk],
        )

        filename = os.path.basename(obj.cv.name)

        return format_html(
            '<a href="{}" target="_blank" rel="noopener">Download ({})</a>',
            url,
            filename,
        )

    def has_add_permission(self, request):
        return False
