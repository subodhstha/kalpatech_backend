from django.core.serializers.json import DjangoJSONEncoder
import json

from apps.audit.services import record_admin_action


def _serialize_value(value):
    if hasattr(value, "pk"):
        return str(value.pk)
    try:
        return json.loads(json.dumps(value, cls=DjangoJSONEncoder))
    except TypeError:
        return str(value)


class AuditLogAdminMixin:
    """Record create, update, and delete actions from Django Admin to AuditLog."""

    def save_model(self, request, obj, form, change):
        changed_fields = list(form.changed_data if change else form.cleaned_data.keys())
        changes = {}
        if change:
            for field in changed_fields:
                old_val = form.initial.get(field)
                new_val = form.cleaned_data.get(field)
                changes[field] = {
                    "old": _serialize_value(old_val),
                    "new": _serialize_value(new_val),
                }
        else:
            for field in changed_fields:
                changes[field] = {
                    "old": None,
                    "new": _serialize_value(form.cleaned_data.get(field)),
                }

        super().save_model(request, obj, form, change)
        record_admin_action(
            request=request,
            action="update" if change else "create",
            instance=obj,
            changed_fields=changed_fields,
            changes=changes,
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
