"""
URL роуты для API v1.

Здесь собираем все роуты из приложений и подключаем через роутер DRF.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

# Импортируем ViewSet'ы из наших приложений
from apps.maps_app.views import MapViewSet
from apps.grenades.views import GrenadeTypeViewSet
from apps.lineups.views import LineupViewSet, CommentViewSet, FavoriteViewSet

# Создаём роутер — он автоматически создаст URL'ы для ViewSet'ов
router = DefaultRouter()
router.register(r'maps', MapViewSet, basename='map')
router.register(r'grenade-types', GrenadeTypeViewSet, basename='grenadetype')
router.register(r'lineups', LineupViewSet, basename='lineup')
router.register(r'favorites', FavoriteViewSet, basename='favorite')

# Nested роуты для комментариев
# Комментарии привязаны к раскидке: /api/v1/lineups/{lineup_pk}/comments/
# DRF не поддерживает nested роутеры из коробки, поэтому делаем вручную через urlpatterns

urlpatterns = [
    # djoser — готовые endpoints регистрации/авторизации
    path('auth/', include('djoser.urls')),
    path('auth/', include('djoser.urls.jwt')),

    # Основные роуты из router
    path('', include(router.urls)),

    # Комментарии к раскидке — nested route
    # GET  /api/v1/lineups/{lineup_pk}/comments/
    # POST /api/v1/lineups/{lineup_pk}/comments/
    path(
        'lineups/<uuid:lineup_pk>/comments/',
        CommentViewSet.as_view({
            'get': 'list',
            'post': 'create',
        }),
        name='lineup-comments',
    ),

    # Отдельный комментарий (PUT, DELETE)
    path(
        'comments/<uuid:pk>/',
        CommentViewSet.as_view({
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy',
        }),
        name='comment-detail',
    ),
]
