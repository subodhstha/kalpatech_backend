from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin

from .models import Blog, BlogCategory


class BlogCategorySerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = BlogCategory

        fields = [
            "id",
            "name",
            "slug",
        ]

        read_only_fields = ["id"]


class BlogSerializer(serializers.ModelSerializer):

    category = BlogCategorySerializer(read_only=True)

    class Meta:
        model = Blog

        fields = [
            "id",
            "category",
            "title",
            "detail_title",
            "highlight_word",
            "slug",
            "description",
            "content",
            "sections",
            "author",
            "author_role",
            "read_time",
            "image",
            "created_at",
        ]

        read_only_fields = fields


class BlogAdminSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):

    class Meta:
        model = Blog

        fields = [
            "id",
            "category",
            "title",
            "detail_title",
            "highlight_word",
            "slug",
            "description",
            "content",
            "sections",
            "author",
            "author_role",
            "read_time",
            "image",
            "is_published",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]