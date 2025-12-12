from django.urls import path

from authentication.views import CustomAuthTokenAPIView

urlpatterns = [
    path("token/", CustomAuthTokenAPIView.as_view(), name="auth-token"),
]
