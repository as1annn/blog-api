from __future__ import annotations

import logging

from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from zoneinfo import available_timezones

logger = logging.getLogger("users")
User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "avatar", "date_joined")


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=50)
    last_name = serializers.CharField(max_length=50)
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs: dict) -> dict:
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return attrs

    def create(self, validated_data: dict):
        password = validated_data.pop("password")
        validated_data.pop("password2", None)

        email = validated_data.get("email")
        logger.info("Registration create() called for email: %s", email)

        user = User.objects.create_user(password=password, **validated_data)
        return user


class RegisterResponseSerializer(serializers.Serializer):
    user = UserSerializer()
    tokens = serializers.DictField(child=serializers.CharField())

    @staticmethod
    def build(user) -> dict:
        refresh = RefreshToken.for_user(user)
        return {
            "user": UserSerializer(user).data,
            "tokens": {"refresh": str(refresh), "access": str(refresh.access_token)},
        }

class UpdateLanguageSerializer(serializers.Serializer):
    preferred_language = serializers.ChoiceField(
        choices=["en", "ru", "kk"],
        error_messages={
            "required": _("This field is required."),
            "invalid_choice": _("Unsupported language."),
        },
    )


class UpdateTimezoneSerializer(serializers.Serializer):
    timezone = serializers.CharField()

    def validate_timezone(self, value):
        if value not in available_timezones():
            raise serializers.ValidationError(
                _("Invalid timezone. Use a valid IANA timezone identifier.")
            )
        return value

from rest_framework import serializers
from zoneinfo import available_timezones


class RegisterSerializer(serializers.ModelSerializer):
    preferred_language = serializers.ChoiceField(
        choices=["en", "ru", "kk"],
        required=False,
        default="en",
    )
    timezone = serializers.CharField(required=False, default="UTC")

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "preferred_language",
            "timezone",
        ]
        extra_kwargs = {
            "password": {"write_only": True},
        }

    def validate_timezone(self, value):
        if value not in available_timezones():
            raise serializers.ValidationError(
                "Invalid timezone. Use a valid IANA timezone identifier."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user