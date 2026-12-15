from rest_framework import serializers

from .models import Testimonial


class TestimonialSerializer(serializers.ModelSerializer):

    class Meta:
        model = Testimonial

        fields = [
            "id",
            "client_name",
            "company",
            "designation",
            "message",
            "rating",
            "image",
            "created_at",
        ]

        read_only_fields = fields


class TestimonialAdminSerializer(TestimonialSerializer):

    class Meta(TestimonialSerializer.Meta):

        fields = [
            *TestimonialSerializer.Meta.fields,
            "is_published",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]