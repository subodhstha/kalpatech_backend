from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin, RichTextJSONAdminMixin

from .models import Project


@admin.register(Project)
class ProjectAdmin(PlaceholderAdminMixin, RichTextJSONAdminMixin, ModelAdmin):
    rich_text_json_fields = ("categories", "highlights")

    list_display = (
        "title",
        "client_name",
        "service",
        "completion_date",
        "is_published",
    )

    list_filter = (
        "service",
        "is_published",
    )

    search_fields = (
        "title",
        "client_name",
        "description",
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
            "Project Overview",
            {
                "description": "Title, client name, and related service.",
                "fields": ("title", "slug", "client_name", "service", "completion_date"),
            },
        ),
        (
            "Details & Media",
            {
                "fields": (
                    "description",
                    "categories",
                    "highlights",
                    "project_url",
                    "image",
                    "image_alt",
                ),
            },
        ),
        (
            "Visibility",
            {
                "fields": ("is_published", "created_at", "updated_at"),
            },
        ),
    )