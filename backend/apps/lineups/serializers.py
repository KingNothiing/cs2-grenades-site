"""
Serializers для раскидок, комментариев, рейтингов, избранного.
"""

from rest_framework import serializers
from .models import Lineup, LineupRating, Comment, Favorite


class LineupListSerializer(serializers.ModelSerializer):
    """
    Serializer для списка раскидок (короткая версия).

    Используется на главной странице, где показываем карточки раскидок.
    """

    # Вложенные serializer'ы — показываем данные связанных моделей
    map = serializers.StringRelatedField()  # → "Dust II"
    grenade_type = serializers.StringRelatedField()  # → "Smoke"
    author = serializers.StringRelatedField()  # → "username"

    # Вычисляемое поле — рейтинг
    rating = serializers.SerializerMethodField()

    class Meta:
        model = Lineup
        fields = (
            'id', 'map', 'grenade_type', 'author', 'title',
            'side', 'difficulty', 'thumbnail', 'tags',
            'views_count', 'rating', 'created_at',
        )
        read_only_fields = ('id', 'views_count', 'rating', 'created_at')

    def get_rating(self, obj):
        """Получить рейтинг раскидки."""
        return obj.get_rating()


class LineupDetailSerializer(serializers.ModelSerializer):
    """
    Serializer для детальной страницы раскидки (полная версия).

    Показываем ВСЮ информацию, включая видео URL и описание.
    """

    map = serializers.StringRelatedField()
    grenade_type = serializers.StringRelatedField()
    author = serializers.StringRelatedField()
    rating = serializers.SerializerMethodField()
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Lineup
        fields = (
            'id', 'map', 'grenade_type', 'author', 'title', 'description',
            'side', 'difficulty', 'video_url', 'thumbnail', 'tags',
            'views_count', 'rating', 'is_favorited', 'is_approved',
            'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'views_count', 'rating', 'is_favorited', 'created_at', 'updated_at')

    def get_rating(self, obj):
        return obj.get_rating()

    def get_is_favorited(self, obj):
        """Проверить, добавил ли текущий пользователь раскидку в избранное."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False


class LineupCreateSerializer(serializers.ModelSerializer):
    """
    Serializer для СОЗДАНИЯ раскидки.

    author — берём из request.user (не из данных клиента).
    is_approved — по умолчанию False (нужна модерация).
    """

    class Meta:
        model = Lineup
        fields = (
            'id', 'map', 'grenade_type', 'title', 'description',
            'side', 'difficulty', 'video_url', 'thumbnail', 'tags',
        )

    def create(self, validated_data):
        """
        При создании добавляем автора из request.user.
        """
        # request передаётся через context при вызове serializer
        request = self.context.get('request')
        validated_data['author'] = request.user
        validated_data['is_approved'] = False  # На модерацию
        return super().create(validated_data)


class CommentSerializer(serializers.ModelSerializer):
    """
    Serializer для комментариев.
    """

    user = serializers.StringRelatedField(read_only=True)
    replies_count = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ('id', 'lineup', 'user', 'parent', 'content', 'created_at', 'updated_at', 'replies_count')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')
        # lineup не обязателен при создании — подставим из URL
        extra_kwargs = {
            'lineup': {'required': False},
        }

    def get_replies_count(self, obj):
        """Количество ответов на комментарий."""
        return obj.replies.count()


class LineupRatingSerializer(serializers.ModelSerializer):
    """Serializer для рейтинга."""

    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = LineupRating
        fields = ('id', 'lineup', 'user', 'vote', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')


class FavoriteSerializer(serializers.ModelSerializer):
    """Serializer для избранного."""

    lineup = LineupListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ('id', 'user', 'lineup', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')
