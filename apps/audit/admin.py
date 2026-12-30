from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied
from unfold.admin import ModelAdmin
from unfold.decorators import display
from unfold.forms import (
    AdminPasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)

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
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_active",
        "is_staff",
        "is_superuser",
        "display_roles",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "groups",
    )

    def _is_staff_admin(self, request):
        return bool(request.user.is_authenticated and request.user.is_active and request.user.is_staff)

    def has_module_permission(self, request):
        return self._is_staff_admin(request)

    def has_view_permission(self, request, obj=None):
        if obj is not None and obj.is_superuser and not request.user.is_superuser:
            return False
        return self._is_staff_admin(request)

    def has_add_permission(self, request):
        return self._is_staff_admin(request)

    def has_change_permission(self, request, obj=None):
        if obj is not None and obj.is_superuser and not request.user.is_superuser:
            return False
        return self._is_staff_admin(request)

    def has_delete_permission(self, request, obj=None):
        if obj is not None and (obj.is_superuser or obj.pk == request.user.pk):
            return False
        return request.user.is_superuser

    def user_change_password(self, request, id, form_url=""):
        if not request.user.is_superuser:
            raise PermissionDenied("Only superusers can reset user passwords.")
        return super().user_change_password(request, id, form_url=form_url)

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if not request.user.is_superuser and "is_superuser" not in readonly:
            readonly.append("is_superuser")
        return readonly

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj is not None and not request.user.is_superuser and "password" in form.base_fields:
            form.base_fields["password"].help_text = "Only superusers can change passwords."
        return form

    def get_queryset(self, request):
        qs = super().get_queryset(request).prefetch_related("groups")
        if not request.user.is_superuser:
            qs = qs.filter(is_superuser=False)
        return qs

    @display(description="Roles")
    def display_roles(self, obj):
        roles = [f"✓ {group.name}" for group in obj.groups.all()]
        if obj.is_superuser:
            roles.insert(0, "✓ Superuser")
        return ", ".join(roles) if roles else "—"
