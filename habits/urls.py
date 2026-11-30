from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import HabitViewSet, PublicHabitViewSet

router = DefaultRouter()

# 1. Публичные привычки.
router.register(r'public', PublicHabitViewSet, basename='public-habit')

# 2. Личные привычки.
router.register(r'', HabitViewSet, basename='habit')

urlpatterns = router.urls


