from rest_framework import serializers

from .models import GalleryImage


class GalleryImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = GalleryImage

        fields = [
            "id",
            "title",
            "slug",
            "album",
            "description",
            "image",
            "alt_text",
            "display_order",
            "created_at",
        ]

        read_only_fields = fields


class GalleryImageAdminSerializer(GalleryImageSerializer):

    class Meta(GalleryImageSerializer.Meta):

        fields = [
            *GalleryImageSerializer.Meta.fields,
            "is_published",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]