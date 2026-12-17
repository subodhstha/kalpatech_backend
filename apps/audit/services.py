from .models import AuditLog


def get_client_ip(request):
    if request is None:
        return None
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip() or None
    return request.META.get("REMOTE_ADDR")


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

    actor = getattr(request, "user", None)
    if actor is not None and not actor.is_authenticated:
        actor = None

    return AuditLog.objects.create(
        actor=actor,
        action=action,
        model_label=model_label,
        object_id=str(object_id),
        changed_fields=sorted(changed_fields),
        ip_address=get_client_ip(request),
    )
