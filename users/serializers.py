from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["email", "first_name", "last_name", "date_birth", "username", "avatar", "password", "diet_type", "allergies", "goal"]

    
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user


class CustomLoginSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        email    = attrs.get("email")
        password = attrs.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError( {"detail": "Invalid credentials"} )

        if not user.is_active:
            raise serializers.ValidationError( {"detail": "Account not activated!"} )

        if not user.check_password(password):
            raise serializers.ValidationError( {"detail": "Invalid credentials"} )

        #Generate tokens manually bcs super().validate(attrs) call authenticate and authenticate will always retunr none if the user i inactive
        #Since authenticate() returned None, SimpleJWT assumes: "No active account found with the given credentials"
        refresh = self.get_token(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }
    

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "first_name",
            "last_name",
            "username",
            "email",
            "avatar",
            "date_birth",
            "diet_type",
            "allergies",
            "goal",
        ]
        read_only_fields = ["id"]


