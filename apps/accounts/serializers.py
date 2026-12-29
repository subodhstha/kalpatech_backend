from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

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


class AdminPasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)

    def validate_email(self, value):
        return value.strip().lower()


class AdminPasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField(required=True)
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False,
    )
    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        trim_whitespace=False,
    )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": ["Passwords do not match."]}
            )

        user = None
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.filter(pk=user_id).first()
        except (TypeError, ValueError, OverflowError):
            user = None

        if (
            user is None
            or not user.is_active
            or not user.is_staff
            or not default_token_generator.check_token(user, attrs["token"])
        ):
            raise serializers.ValidationError(
                {"token": ["Password reset link is invalid or has expired."]}
            )

        try:
            validate_password(attrs["new_password"], user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                {"new_password": exc.messages}
            ) from exc

        attrs["user"] = user
        return attrs

    def save(self, **kwargs):
        user = self.validated_data["user"]
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return user