from rest_framework import serializers
from .models import Inquiry


class InquirySerializer(serializers.ModelSerializer):

    class Meta:
        model = Inquiry

        fields = [
            "id",
            "name",
            "email",
            "phone",
            "subject",
            "message",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]


class InquiryAdminSerializer(InquirySerializer):

    class Meta(InquirySerializer.Meta):

        fields = [
            *InquirySerializer.Meta.fields,
            "status",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]