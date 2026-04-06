from rest_framework import viewsets, permissions
from .models import GrenadeType
from .serializers import GrenadeTypeSerializer


class GrenadeTypeViewSet(viewsets.ModelViewSet):
    """
    ViewSet для типов гранат.
    Полный CRUD + только для авторизованных (чтение — все).
    """

    serializer_class = GrenadeTypeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = GrenadeType.objects.all()
