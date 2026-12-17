from apps.audit.services import record_admin_action


class AuditLogAdminMixin:
    """Record create, update, and delete actions from Django Admin to AuditLog."""

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        changed_fields = form.changed_data if change else form.cleaned_data.keys()
        record_admin_action(
            request=request,
            action="update" if change else "create",
            instance=obj,
            changed_fields=changed_fields,
        )

    def delete_model(self, request, obj):
        object_id = obj.pk
        model_label = obj._meta.label_lower
        super().delete_model(request, obj)
        record_admin_action(
            request=request,
            action="delete",
            model_label=model_label,
            object_id=object_id,
        )

    def delete_queryset(self, request, queryset):
        targets = [(obj.pk, obj._meta.label_lower) for obj in queryset]
        super().delete_queryset(request, queryset)
        for object_id, model_label in targets:
            record_admin_action(
                request=request,
                action="delete",
                model_label=model_label,
                object_id=object_id,
            )
