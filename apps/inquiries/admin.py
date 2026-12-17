

from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin
from .models import Inquiry


@admin.register(Inquiry)
class InquiryAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "name",
        "email",
        "subject",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
        "subject",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Sender Details",
            {
                "fields": ("name", "email"),
            },
        ),
        (
            "Message",
            {
                "fields": ("subject", "message"),
            },
        ),
        (
            "Status & Dates",
            {
                "fields": ("status", "created_at", "updated_at"),
            },
        ),
    )
