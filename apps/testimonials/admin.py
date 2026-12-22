from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin

from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "client_name",
        "company",
        "rating",
        "is_published",
        "created_at",
    )

    list_filter = (
        "rating",
        "is_published",
    )

    search_fields = (
        "client_name",
        "company",
        "message",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Client Information",
            {
                "fields": ("client_name", "company", "designation", "image", "rating"),
            },
        ),
        (
            "Testimonial & Visibility",
            {
                "fields": ("message", "is_published", "created_at", "updated_at"),
            },
        ),
    )