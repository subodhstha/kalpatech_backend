import uuid

from .models import AuditLog


def get_client_ip(request):
    if request is None:
        return None
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip() or None
    return request.META.get("REMOTE_ADDR")


def get_user_agent(request):
    if request is None:
        return ""
    return request.META.get("HTTP_USER_AGENT", "")


def get_request_id(request):
    if request is None:
        return None
    raw_id = getattr(request, "request_id", None) or request.META.get("HTTP_X_REQUEST_ID")
    if raw_id:
        try:
            return uuid.UUID(str(raw_id))
        except (ValueError, TypeError):
            pass
    return uuid.uuid4()


def record_admin_action(
    *,
    request,
    action,
    instance=None,
    changed_fields=(),
    changes=None,
    model_label=None,
    object_id=None,
):
    if instance is not None:
        model_label = instance._meta.label_lower
        object_id = instance.pk

    actor = getattr(request, "user", None)
    if actor is not None and not actor.is_authenticated:
        actor = None

    actor_email = getattr(actor, "email", "") or "" if actor is not None else ""
    request_method = (getattr(request, "method", "") or "")[:10] if request is not None else ""
    request_path = (getattr(request, "path", "") or "")[:500] if request is not None else ""

    if request is not None:
        recorded = getattr(request, "_audit_recorded", None)
        if recorded is None:
            recorded = {}
            request._audit_recorded = recorded
        key = (model_label, str(object_id), action)
        if key in recorded:
            existing = recorded[key]
            if changed_fields and not existing.changed_fields:
                existing.changed_fields = sorted(changed_fields)
            if changes and not existing.changes:
                existing.changes = changes
            if changed_fields or changes:
                existing.save(update_fields=["changed_fields", "changes"])
            return existing

    log = AuditLog.objects.create(
        actor=actor,
        actor_email=actor_email,
        action=action,
        model_label=model_label,
        object_id=str(object_id),
        changed_fields=sorted(changed_fields),
        changes=changes or {},
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        request_id=get_request_id(request),
        request_method=request_method,
        request_path=request_path,
    )
    if request is not None:
        request._audit_recorded[(model_label, str(object_id), action)] = log
    return log
