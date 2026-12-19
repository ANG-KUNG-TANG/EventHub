from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import LoginView, UserViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")

urlpatterns = [path("auth/login/", LoginView.as_view())] + router.urls