from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(
        source="actor.get_username",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_username",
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
        ]
        read_only_fields = fields
