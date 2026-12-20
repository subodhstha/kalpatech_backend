from django.contrib.auth import get_user_model

from django.contrib.auth.password_validation import (
    validate_password
)

from django.core.exceptions import (
    ValidationError as DjangoValidationError
)

from rest_framework import serializers

from shared.serializers import XSSProtectedSerializerMixin


User = get_user_model()


class AccountSerializer(XSSProtectedSerializerMixin, serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        trim_whitespace=False,
    )

    class Meta:

        model = User

        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "date_joined",
            "password",
        ]

        read_only_fields = [
            "id",
            "date_joined",
        ]

    def validate(self, attrs):

        password = attrs.get("password")

        if self.instance is None and not password:

            raise serializers.ValidationError(
                {
                    "password": "Password is required."
                }
            )

        if password is not None:

            candidate = User(

                username=attrs.get(
                    "username",
                    getattr(self.instance, "username", ""),
                ),

                email=attrs.get(
                    "email",
                    getattr(self.instance, "email", ""),
                ),

                first_name=attrs.get(
                    "first_name",
                    getattr(self.instance, "first_name", ""),
                ),

                last_name=attrs.get(
                    "last_name",
                    getattr(self.instance, "last_name", ""),
                ),

            )

            try:

                validate_password(
                    password,
                    candidate,
                )

            except DjangoValidationError as exc:

                raise serializers.ValidationError(
                    {
                        "password": exc.messages
                    }
                ) from exc

        return attrs

    def create(self, validated_data):

        return User.objects.create_user(
            **validated_data
        )

    def update(self, instance, validated_data):

        password = validated_data.pop(
            "password",
            None,
        )

        for field, value in validated_data.items():

            setattr(instance, field, value)

        if password is not None:

            instance.set_password(password)

        instance.save()

        return instance