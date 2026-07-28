from rest_framework import serializers
from django.contrib.auth import authenticate

from .models import User


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    password_confirm = serializers.CharField(
        write_only=True,
    )

    class Meta:
        model = User
        fields = [
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
            "phone_number",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {
                    "password": "Passwords do not match."
                }
            )

        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")

        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data,
        )

        return user


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login with email and password.
    Returns authenticated user after validation.
    """
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,
                password=password,
            )
            
            if not user:
                raise serializers.ValidationError(
                    "Invalid email or password."
                )
            
            if not user.is_active:
                raise serializers.ValidationError(
                    "This user account is inactive."
                )
        else:
            raise serializers.ValidationError(
                "Email and password are required."
            )

        attrs['user'] = user
        return attrs


class UserDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for returning authenticated user information.
    """
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "role",
        ]
        read_only_fields = [
            "id",
            "email",
            "role",
        ]


class PasswordChangeSerializer(serializers.ModelSerializer):
    current_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    confirm_new_password = serializers.CharField(required=True, min_length=8)

    class Meta:
        model = User
        fields = ['current_password', 'new_password', 'confirm_new_password']


class PasswordResetRequestSerializer(
    serializers.Serializer
):

    email = serializers.EmailField()

    def validate_email(self, value):

        user = User.objects.filter(
            email=value
        ).first()

        if user:
            self.context["user"] = user

        return value