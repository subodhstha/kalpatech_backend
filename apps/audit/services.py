from .models import AuditLog


def record_admin_action(
    *,
    request,
    action,
    instance=None,
    changed_fields=(),
    model_label=None,
    object_id=None,
):
    if instance is not None:
        model_label = instance._meta.label_lower
        object_id = instance.pk

    actor = request.user
    if not actor.is_authenticated:
        actor = None

    return AuditLog.objects.create(
        actor=actor,
        action=action,
        model_label=model_label,
        object_id=str(object_id),
        changed_fields=sorted(changed_fields),
        ip_address=request.META.get("REMOTE_ADDR"),
    )
