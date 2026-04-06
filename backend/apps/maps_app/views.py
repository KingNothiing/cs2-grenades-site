"""
ViewSet для модели Map.

ViewSet — это класс, который автоматически создаёт CRUD endpoints:
- GET /api/v1/maps/       → список всех карт
- GET /api/v1/maps/{id}/  → одна карта
- POST /api/v1/maps/      → создать карту (только админ)
- PUT /api/v1/maps/{id}/  → обновить карту (только админ)
- DELETE /api/v1/maps/{id}/ → удалить карту (только админ)

Мы переопределяем get_queryset — чтобы показывать только активные карты.
"""

from rest_framework import viewsets, permissions
from .models import Map
from .serializers import MapSerializer


class MapViewSet(viewsets.ModelViewSet):
    """
    ViewSet для карт.

    ModelViewSet = полный CRUD (Create, Read, Update, Delete)
    """

    serializer_class = MapSerializer

    # Разрешения:
    # IsAuthenticatedOrReadOnly — читать могут все, писать только авторизованные
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Возвращаем QuerySet — набор объектов из БД.

        Если пользователь НЕ админ — показываем только активные карты.
        Если админ — все карты (включая отключённые).
        """
        user = self.request.user

        # user.is_authenticated — вошёл ли пользователь
        # user.is_staff — является ли сотрудником (админом)
        if user.is_authenticated and user.is_staff:
            return Map.objects.all()

        # Обычным пользователям — только активные карты
        return Map.objects.filter(is_active=True)
