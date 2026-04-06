from rest_framework import serializers
from .models import GrenadeType


class GrenadeTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrenadeType
        fields = ('id', 'name', 'display_name', 'icon', 'created_at')
        read_only_fields = ('id', 'created_at')
