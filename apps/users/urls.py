from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.urls import path
from .views import MeView
from django.urls import path
from .views import UpdateLanguageView, UpdateTimezoneView


from apps.users.views import RegisterViewSet

router = DefaultRouter()
router.register(r"register", RegisterViewSet, basename="register")

urlpatterns = [
    path("", include(router.urls)),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("me/", MeView.as_view(), name="me"),
    path("language/", UpdateLanguageView.as_view(), name="auth-language"),
    path("timezone/", UpdateTimezoneView.as_view(), name="auth-timezone"),

]
