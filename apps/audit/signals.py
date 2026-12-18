import json

from django.core.serializers.json import DjangoJSONEncoder
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .middleware import get_current_request
from .services import record_admin_action

IGNORED_MODELS = {
    "audit.auditlog",
    "auditlog.logentry",
    "admin.logentry",
    "sessions.session",
    "migrations.migration",
    "contenttypes.contenttype",
}


def _serialize_field_value(value):
    if hasattr(value, "pk"):
        return str(value.pk)
    try:
        return json.loads(json.dumps(value, cls=DjangoJSONEncoder))
    except TypeError:
        return str(value)


def _get_admin_request():
    request = get_current_request()
    if request is None:
        return None
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return None
    if not (user.is_staff or user.is_superuser):
        return None
    return request


def _already_recorded(request, model_label, object_id, action):
    recorded = getattr(request, "_audit_recorded", None)
    return bool(recorded and (model_label, str(object_id), action) in recorded)


@receiver(pre_save)
def audit_pre_save(sender, instance, **kwargs):
    model_label = sender._meta.label_lower
    if model_label in IGNORED_MODELS or kwargs.get("raw"):
        return
    if _get_admin_request() is None:
        return
    if instance._state.adding or instance.pk is None:
        return

    try:
        existing = sender._default_manager.get(pk=instance.pk)
    except sender.DoesNotExist:
        return

    old_values = {}
    for field in sender._meta.concrete_fields:
        old_values[field.name] = _serialize_field_value(getattr(existing, field.name))
    instance._audit_old_values = old_values


@receiver(post_save)
def audit_post_save(sender, instance, created, **kwargs):
    model_label = sender._meta.label_lower
    if model_label in IGNORED_MODELS or kwargs.get("raw"):
        return
    request = _get_admin_request()
    if request is None:
        return

    action = "create" if created else "update"
    if _already_recorded(request, model_label, instance.pk, action):
        return

    changes = {}
    changed_fields = []

    if created:
        for field in sender._meta.concrete_fields:
            new_val = _serialize_field_value(getattr(instance, field.name))
            changed_fields.append(field.name)
            changes[field.name] = {"old": None, "new": new_val}
    else:
        old_values = getattr(instance, "_audit_old_values", None) or {}
        update_fields = kwargs.get("update_fields")
        for field in sender._meta.concrete_fields:
            if update_fields is not None and field.name not in update_fields:
                continue
            new_val = _serialize_field_value(getattr(instance, field.name))
            old_val = old_values.get(field.name)
            if old_values and old_val == new_val:
                continue
            changed_fields.append(field.name)
            changes[field.name] = {"old": old_val, "new": new_val}

    record_admin_action(
        request=request,
        action=action,
        instance=instance,
        changed_fields=changed_fields,
        changes=changes,
    )


@receiver(post_delete)
def audit_post_delete(sender, instance, **kwargs):
    model_label = sender._meta.label_lower
    if model_label in IGNORED_MODELS:
        return
    request = _get_admin_request()
    if request is None:
        return

    if _already_recorded(request, model_label, instance.pk, "delete"):
        return

    record_admin_action(
        request=request,
        action="delete",
        model_label=model_label,
        object_id=instance.pk,
    )
