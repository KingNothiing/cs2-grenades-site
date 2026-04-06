"""
Serializer для модели Map.
"""

from rest_framework import serializers
from .models import Map


class MapSerializer(serializers.ModelSerializer):
    """
    Простой serializer — просто превращаем модель в JSON и обратно.
    """

    class Meta:
        model = Map
        fields = ('id', 'name', 'display_name', 'image', 'is_active', 'created_at')
        read_only_fields = ('id', 'created_at')
