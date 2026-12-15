from django.contrib import admin

from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):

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