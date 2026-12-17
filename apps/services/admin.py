from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin

from .models import Service, ServiceCategory


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "id",
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


@admin.register(Service)
class ServiceAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "title",
        "category",
        "display_order",
        "is_published",
        "created_at",
    )

    list_filter = (
        "category",
        "is_published",
    )

    search_fields = (
        "title",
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
            "Service Information",
            {
                "description": "Basic details about the service offered.",
                "fields": ("title", "slug", "category", "display_order"),
            },
        ),
        (
            "Description & Image",
            {
                "fields": ("description", "image"),
            },
        ),
        (
            "Visibility",
            {
                "fields": ("is_published", "created_at", "updated_at"),
            },
        ),
    )