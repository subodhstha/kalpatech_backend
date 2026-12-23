from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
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


admin.site.unregister(Group)


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_superuser",
        "display_roles",
    )

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("groups")

    @display(description="Roles")
    def display_roles(self, obj):
        roles = [f"✓ {group.name}" for group in obj.groups.all()]
        if obj.is_superuser:
            roles.insert(0, "✓ Superuser")
        return ", ".join(roles) if roles else "—"
