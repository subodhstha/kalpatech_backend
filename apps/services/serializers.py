from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin

from .models import Service, ServiceCategory


class ServiceCategorySerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = ServiceCategory

        fields = [
            "id",
            "name",
            "slug",
        ]

        read_only_fields = ["id"]


class ServiceSerializer(serializers.ModelSerializer):

    category = ServiceCategorySerializer(
        read_only=True
    )

    class Meta:
        model = Service

        fields = [
            "id",
            "category",
            "title",
            "slug",
            "tagline",
            "description",
            "content",
            "features",
            "tech_stack",
            "process_steps",
            "faqs",
            "image",
            "display_order",
            "created_at",
        ]

        read_only_fields = fields


class ServiceAdminSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = Service

        fields = [
            "id",
            "category",
            "title",
            "slug",
            "tagline",
            "description",
            "content",
            "features",
            "tech_stack",
            "process_steps",
            "faqs",
            "image",
            "display_order",
            "is_published",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]