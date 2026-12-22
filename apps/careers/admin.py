from django.contrib import admin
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
                "fields": ("title", "slug", "department", "location", "employment_type", "deadline"),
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
        "created_at",
    )

    list_filter = (
        "status",
        "job",
    )

    search_fields = (
        "full_name",
        "email",
    )

    readonly_fields = (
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

    def has_add_permission(self, request):

        return False