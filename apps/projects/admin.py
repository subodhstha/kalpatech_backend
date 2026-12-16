from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):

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