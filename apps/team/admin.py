from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin

from .models import TeamMember


@admin.register(TeamMember)
class TeamMemberAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "name",
        "designation",
        "display_order",
        "is_published",
    )

    list_filter = (
        "is_published",
    )

    search_fields = (
        "name",
        "designation",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Member Profile",
            {
                "fields": (
                    "name",
                    "designation",
                    "biography",
                    "image",
                    "linkedin_url",
                    "display_order",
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