from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(ModelAdmin):
    list_display = (
        "created_at",
        "actor",
        "display_action",
        "model_label",
        "object_id",
        "ip_address",
    )
    list_filter = ("action", "model_label", "created_at")
    search_fields = ("actor__username", "model_label", "object_id", "ip_address")
    readonly_fields = (
        "actor",
        "action",
        "model_label",
        "object_id",
        "changed_fields",
        "ip_address",
        "created_at",
    )
    ordering = ("-created_at", "-id")

    @display(
        description="Action",
        label={
            AuditLog.Action.CREATE: "success",
            AuditLog.Action.UPDATE: "info",
            AuditLog.Action.DELETE: "danger",
        },
    )
    def display_action(self, obj):
        return obj.action

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
