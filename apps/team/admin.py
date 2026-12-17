from django.contrib import admin

from .models import TeamMember


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):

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