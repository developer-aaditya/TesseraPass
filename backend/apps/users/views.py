from django.contrib.auth.models import update_last_login
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
    CustomTokenObtainPairSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)

# class AuthRateThrottle(AnonRateThrottle):
#     """
#     Custom throttle class for authentication endpoints.
#     Limits the number of requests to prevent brute-force attacks.
#     """
#     scope = 'auth'


class UserRegistrationView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        update_last_login(None, user)  # Update last login time upon registration
        tokens = CustomTokenObtainPairSerializer.get_token(user)
        return Response(
            {
                "message": "User registered successfully.",
                "user": UserProfileSerializer(
                    user, context=self.get_serializer_context()
                ).data,
                "tokens": {
                    "refresh": str(tokens),
                    "access": str(tokens.access_token),
                },
            },
            status=status.HTTP_201_CREATED,
        )


class UserLoginView(TokenObtainPairView):
    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        update_last_login(None, user)  # Update last login time upon successful login
        tokens = CustomTokenObtainPairSerializer.get_token(user)
        return Response(
            {
                "message": "User logged in successfully.",
                "user": UserProfileSerializer(
                    user, context=self.get_serializer_context()
                ).data,
                "tokens": {
                    "refresh": str(tokens),
                    "access": str(tokens.access_token),
                },
            },
            status=status.HTTP_200_OK,
        )


class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
