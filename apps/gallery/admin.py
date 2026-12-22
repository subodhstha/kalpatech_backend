from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin

from .models import GalleryImage


@admin.register(GalleryImage)
class GalleryImageAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "title",
        "display_order",
        "is_published",
        "created_at",
    )

    list_filter = (
        "is_published",
    )

    search_fields = (
        "title",
        "description",
        "alt_text",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Photo Details",
            {
                "fields": ("title", "slug", "album", "image", "alt_text", "display_order"),
            },
        ),
        (
            "Description & Visibility",
            {
                "fields": ("description", "is_published", "created_at", "updated_at"),
            },
        ),
    )