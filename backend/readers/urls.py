# reader/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReadingProgressViewSet

router = DefaultRouter()
router.register(r'', ReadingProgressViewSet, basename='progress')

urlpatterns = [
    path('', include(router.urls)),
]