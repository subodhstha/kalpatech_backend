from rest_framework import serializers

from .models import Blog, BlogCategory


class BlogCategorySerializer(serializers.ModelSerializer):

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
            "slug",
            "description",
            "content",
            "author",
            "image",
            "created_at",
        ]

        read_only_fields = fields


class BlogAdminSerializer(serializers.ModelSerializer):

    class Meta:
        model = Blog

        fields = [
            "id",
            "category",
            "title",
            "slug",
            "description",
            "content",
            "author",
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