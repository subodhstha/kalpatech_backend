from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.decorators import display

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(ModelAdmin):
    list_display = (
        "created_at",
        "actor",
        "actor_email",
        "display_action",
        "model_label",
        "object_id",
        "request_method",
        "request_path",
        "ip_address",
    )
    list_filter = ("action", "model_label", "request_method", "created_at")
    search_fields = (
        "actor__username",
        "actor_email",
        "model_label",
        "object_id",
        "ip_address",
        "request_id",
        "request_path",
    )
    readonly_fields = (
        "actor",
        "actor_email",
        "action",
        "model_label",
        "object_id",
        "changed_fields",
        "changes",
        "ip_address",
        "user_agent",
        "request_id",
        "request_method",
        "request_path",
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
