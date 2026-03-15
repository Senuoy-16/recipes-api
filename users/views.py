from django.core.cache import cache
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import mixins, status, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.exceptions import PermissionDenied

from .models import User
from .serializers import (CustomLoginSerializer, RegisterSerializer,
                          UserSerializer)
from .tasks import send_activation_email
from .throttles import *
from .tokens import account_activation_token



#Custom authentication to reads JWT from the cookie not from headers authorization Bearer
class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        token = request.COOKIES.get("access")
        if not token:
            return None
        validated_token = self.get_validated_token(token)
        return self.get_user(validated_token), validated_token

class RegisterView(APIView):
    parser_classes   = [MultiPartParser, FormParser]
    throttle_classes = [RegisterThrottle]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            user = serializer.save()

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = account_activation_token.make_token(user)
        link = f"http://localhost:8000/api/v1/activate/{uid}/{token}/"

        send_activation_email.delay(user.email, link)

        return Response({"message": "Check your email to confirm your registeration"})

class ActivateAccountView(APIView):
    throttle_classes = [ActivationThrottle]

    def get(self, request, uidb64, token):
        try:
            uid = urlsafe_base64_decode(uidb64).decode()
            user = User.objects.get(pk=uid)
        except Exception:
            return Response({"error": "Invalid link"}, status=400)
        
        if user.is_active:
                return Response({"message": "Account already activated !"})

        if account_activation_token.check_token(user, token):
            with transaction.atomic():
                user.is_active = True
                user.save()
            return Response({"message": "Account activated"})
        else:
            return Response(
                {"error": "Activation link is invalid or expired"},
                status=status.HTTP_400_BAD_REQUEST
            )        

class ResendActivationView(APIView):
    throttle_classes = [ResendActivationThrottle]

    def post(self, request):
        email = request.data.get("email")

        try:
            user = get_object_or_404(User, email=email)

            if user.is_active:
                return Response( {"message": "Already activated"}, status=status.HTTP_200_OK )

            block_key    = f"resend_block_{email}"
            attempts_key = f"resend_attempts_{email}"

            # If user is currently blocked
            if cache.get(block_key):
                remaining = cache.ttl(block_key) if hasattr(cache, "ttl") else None
                
                message = (
                    f"You must wait {remaining} seconds before retrying."
                    if remaining
                    else "You must wait before retrying."
                )

                return Response(
                    {"error": message},
                    status=status.HTTP_429_TOO_MANY_REQUESTS
                )

            attempts = cache.get(attempts_key, 0) + 1
            cache.set(attempts_key, attempts, timeout=60 * 60)

            #Custom progressive timeout
            if attempts == 1:
                timeout = 60 * 1
            elif attempts == 2:
                timeout = 60 * 5 
            else:
                timeout = 60 * 15 # 15 min max

            cache.set(block_key, True, timeout=timeout)


            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = account_activation_token.make_token(user)
            link = f"http://localhost:8000/api/v1/activate/{uid}/{token}/"

            send_activation_email.delay(user.email, link)

            return Response( {"message": "Activation email resent successfully"}, status=status.HTTP_200_OK )

        except User.DoesNotExist:
            return Response( {"error": "User not found"}, status=status.HTTP_404_NOT_FOUND )

class LoginView(TokenObtainPairView):
    serializer_class = CustomLoginSerializer
    throttle_classes = [LoginThrottle]
    
    def post(self, request, *args, **kwargs):
        serializer = CustomLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tokens = serializer.validated_data

        response = Response({"message": "Login successful"}, status=status.HTTP_200_OK)

        # Set HttpOnly cookies
        response.set_cookie(
            key="access",
            value=tokens["access"],
            httponly=True,
            secure=False,
            samesite="Strict",
            max_age=15*60 
        )

        response.set_cookie(
            key="refresh",
            value=tokens["refresh"],
            httponly=True,
            secure=False,
            samesite="Strict",
            max_age=7*24*60*60 
        )

        return response
    
class LogoutView(APIView):
    permission_classes     = [IsAuthenticated]
    authentication_classes = [CookieJWTAuthentication]
    throttle_classes       = [LogoutThrottle]

    def post(self, request):
        response = Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
        refresh_token = request.COOKIES.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except TokenError:
                return Response({"error": "Invalid refresh token"}, status=400)

        response.delete_cookie("access")
        response.delete_cookie("refresh")
        return response

class TokenRefreshView(APIView):
    throttle_classes = [TokenRefreshThrottle]

    def post(self, request):
        refresh_token = request.COOKIES.get("refresh")
        if not refresh_token:
            return Response({"error": "Refresh token missing"}, status=401)
        try:
            token = RefreshToken(refresh_token)
            access = token.access_token

            response = Response({"message": "Access token refreshed"}, status=200)
            response.set_cookie("access", str(access), httponly=True, max_age=5*60, samesite="Lax", secure=False)
            return response
        except TokenError:
            return Response({"error": "Invalid refresh token"}, status=401)

class UserPagination(PageNumberPagination):
    page_size             = 10
    max_page_size         = 25
    page_size_query_param = 'page_size'

class UserViewSet(viewsets.GenericViewSet,
                  mixins.ListModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.UpdateModelMixin,
                  mixins.DestroyModelMixin):
    serializer_class       = UserSerializer
    pagination_class       = UserPagination
    permission_classes     = [IsAuthenticated]
    authentication_classes = [CookieJWTAuthentication]

    def get_throttles(self):
        if self.action in ["list", "retrieve"]:
            return [UserProfileThrottle()]

        if self.action in ["update", "partial_update"]:
            return [UserUpdateThrottle()]

        if self.action == "destroy":
            return [UserDeleteThrottle()]

        return super().get_throttles()

    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        if self.action == "list":
            raise PermissionDenied("You cannot list users")
        return User.objects.filter(id=self.request.user.id)
 

