from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    RegisterView, 
    UserProfileView,
    RequestPasswordResetView, 
    ConfirmPasswordResetView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth_register'),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('profile/', UserProfileView.as_view(), name='user_profile'),

    # Password Reset Routes
    path('forgot-password/', RequestPasswordResetView.as_view(), name='forgot-password-request'),
    path('reset-password/', ConfirmPasswordResetView.as_view(), name='forgot-password-confirm'),
]