from django.contrib import admin
from .models import GrenadeType


@admin.register(GrenadeType)
class GrenadeTypeAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'name', 'created_at')
    search_fields = ('name', 'display_name')
