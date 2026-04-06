"""
Регистрация моделей раскидок в админке.

Админка — интерфейс для модерации.
Модератор может одобрять/отклонять раскидки.
"""

from django.contrib import admin
from .models import Lineup, LineupRating, Comment, Favorite


@admin.register(Lineup)
class LineupAdmin(admin.ModelAdmin):
    """Настройка админки для раскидок."""

    list_display = (
        'title', 'map', 'grenade_type', 'author',
        'side', 'difficulty', 'is_approved', 'views_count', 'created_at',
    )

    # Фильтры справа
    list_filter = ('is_approved', 'side', 'difficulty', 'map', 'grenade_type')

    # Поля для поиска
    search_fields = ('title', 'description', 'tags')

    # Можно менять прямо в списке
    list_editable = ('is_approved',)

    # Даты только для чтения
    readonly_fields = ('views_count', 'created_at', 'updated_at')

    fieldsets = (
        ('Основное', {
            'fields': ('map', 'grenade_type', 'author', 'title', 'description')
        }),
        ('Медиа', {
            'fields': ('video_url', 'thumbnail')
        }),
        ('Мета', {
            'fields': ('side', 'difficulty', 'tags', 'is_approved', 'views_count')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'lineup', 'content', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('content',)


@admin.register(LineupRating)
class LineupRatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'lineup', 'vote', 'created_at')
    list_filter = ('vote',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'lineup', 'created_at')
    list_filter = ('created_at',)
