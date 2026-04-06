"""
URL роуты для lineups приложения.

Подключаем комментарии к раскидкам:
GET/POST /api/v1/lineups/{lineup_pk}/comments/
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LineupViewSet, CommentViewSet, FavoriteViewSet

# Роутер для lineups
router = DefaultRouter()
router.register(r'lineups', LineupViewSet, basename='lineup')

# Nested роутер для комментариев (комментарии внутри раскидки)
# Пока используем простой подход — регистрируем comments отдельно
# В config/api_urls.py подключим правильно

urlpatterns = [
    path('', include(router.urls)),
]
