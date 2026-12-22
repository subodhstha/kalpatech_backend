from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin

from .models import TeamMember


class TeamMemberSerializer(serializers.ModelSerializer):

    class Meta:
        model = TeamMember

        fields = [
            "id",
            "name",
            "designation",
            "biography",
            "image",
            "linkedin_url",
            "display_order",
            "created_at",
        ]

        read_only_fields = fields


class TeamMemberAdminSerializer(XSSProtectedSerializerMixin, TeamMemberSerializer):

    class Meta(TeamMemberSerializer.Meta):

        fields = [
            *TeamMemberSerializer.Meta.fields,
            "is_published",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]