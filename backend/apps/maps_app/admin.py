"""
Регистрация Map в админке.
"""

from django.contrib import admin
from .models import Map


@admin.register(Map)
class MapAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'name', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'display_name')
    list_editable = ('is_active',)  # Можно менять прямо в списке
