from django.contrib import admin

from .models import GalleryImage


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):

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