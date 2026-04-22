from django.urls import path
from .views import RegisterView, LoginView, UserRoleView, UserProgressView, GoogleLoginView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register', RegisterView.as_view(), name='register'),
    path('login', LoginView.as_view(), name='login'),
    path('google', GoogleLoginView.as_view(), name='google_login'),
    path('token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
    path('me', UserRoleView.as_view(), name='user_me'),
    path('progress', UserProgressView.as_view(), name='user_progress'),
]
