from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import *

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("activate/<uidb64>/<token>/", ActivateAccountView.as_view()),
    path("resend-activation/", ResendActivationView.as_view()),
    path("login/", LoginView.as_view()),
    path("logout/", LogoutView.as_view()),            
    path("refresh/", TokenRefreshView.as_view()),
]

router = DefaultRouter()
router.register('users', UserViewSet, basename='users')

urlpatterns += router.urls