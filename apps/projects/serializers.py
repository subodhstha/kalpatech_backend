from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin

from .models import Project


class ProjectSerializer(serializers.ModelSerializer):

    class Meta:
        model = Project

        fields = [
            "id",
            "service",
            "title",
            "slug",
            "description",
            "categories",
            "highlights",
            "client_name",
            "image",
            "image_alt",
            "completion_date",
            "project_url",
            "created_at",
        ]

        read_only_fields = fields


class ProjectAdminSerializer(XSSProtectedSerializerMixin, ProjectSerializer):

    class Meta(ProjectSerializer.Meta):

        fields = [
            *ProjectSerializer.Meta.fields,
            "is_published",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]