from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, EventViewSet
from rest_framework.routers import DefaultRouter

router = DefaultRouter(trailing_slash=False)
router.register("events", EventViewSet, basename="event")
router.register("categories", CategoryViewSet, basename="category")

urlpatterns = router.urls