"""
Модели для раскидок гранат.

Lineup — одна раскидка (видео + описание + метаданные).
LineupRating — рейтинг (+1/-1) для раскидки.
Comment — комментарий к раскидке.
Favorite — избранное (пользователь добавил раскидку в избранное).
"""

import uuid
from django.db import models
from django.conf import settings
from apps.core.models import TimeStampedModel


class Lineup(TimeStampedModel):
    """
    Модель раскидки гранаты.

    Это ГЛАВНАЯ модель проекта. Каждая раскидка содержит:
    - Какую карту (Map)
    - Какой тип гранаты (GrenadeType)
    - Кто автор (User)
    - Видео (YouTube URL)
    - Описание, теги, сложность
    """

    class Side(models.TextChoices):
        """Сторона в CS2."""
        T = 't', 'Terrorist'
        CT = 'ct', 'Counter-Terrorist'

    class Difficulty(models.TextChoices):
        """Сложность выполнения."""
        EASY = 'easy', 'Легко'
        MEDIUM = 'medium', 'Средне'
        HARD = 'hard', 'Сложно'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # СВЯЗИ С ДРУГИМИ МОДЕЛЯМИ (Foreign Keys)
    # map — какая карта (dust2, mirage...)
    map = models.ForeignKey(
        'maps_app.Map',
        on_delete=models.CASCADE,  # Если удалят карту — удалятся все раскидки
        related_name='lineups',     # Обратная связь: map.lineups — все раскидки карты
        verbose_name='Карта',
    )

    # grenade_type — тип гранаты (smoke, flash...)
    grenade_type = models.ForeignKey(
        'grenades.GrenadeType',
        on_delete=models.CASCADE,
        related_name='lineups',
        verbose_name='Тип гранаты',
    )

    # author — кто создал раскидку
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # Наша кастомная модель User
        on_delete=models.CASCADE,
        related_name='lineups',
        verbose_name='Автор',
    )

    # ИНФОРМАЦИЯ О РАСКИДКЕ
    title = models.CharField(
        'Заголовок',
        max_length=200,
        help_text='Пример: Smoke A-site from CT spawn',
    )

    description = models.TextField(
        'Описание',
        blank=True,
        default='',
        help_text='Подробное описание раскидки',
    )

    side = models.CharField(
        'Сторона',
        max_length=2,
        choices=Side.choices,
        default=Side.T,
    )

    video_url = models.URLField(
        'URL видео (YouTube)',
        max_length=500,
        help_text='Ссылка на YouTube видео',
    )

    thumbnail = models.ImageField(
        'Превью',
        upload_to='thumbnails/',
        blank=True,
        null=True,
    )

    # Теги — можно использовать простые (через запятую) или ManyToMany
    # Для MVP — простой CharField, потом можно заменить на ManyToMany
    tags = models.CharField(
        'Теги',
        max_length=200,
        blank=True,
        default='',
        help_text='Теги через запятую: a-site, execute, retake',
    )

    difficulty = models.CharField(
        'Сложность',
        max_length=6,
        choices=Difficulty.choices,
        default=Difficulty.EASY,
    )

    # МОДЕРАЦИЯ
    is_approved = models.BooleanField(
        'Одобрено',
        default=False,
        help_text='True = раскидка видна всем, False = на модерации',
    )

    views_count = models.PositiveIntegerField(
        'Просмотры',
        default=0,
        editable=False,
    )

    class Meta:
        db_table = 'lineups'
        verbose_name = 'раскидка'
        verbose_name_plural = 'раскидки'
        ordering = ['-created_at']  # Новые сверху
        indexes = [
            # Индексы ускоряют запросы
            models.Index(fields=['map', 'grenade_type']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return self.title

    def increment_views(self):
        """Увеличить счётчик просмотров на 1."""
        self.views_count += 1
        self.save(update_fields=['views_count'])

    def get_rating(self):
        """Получить суммарный рейтинг (+1/-1)."""
        return self.ratings.aggregate(total=models.Sum('vote'))['total'] or 0


class LineupRating(TimeStampedModel):
    """
    Рейтинг раскидки (+1 или -1).

    Один пользователь = один голос на раскидку.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    lineup = models.ForeignKey(
        Lineup,
        on_delete=models.CASCADE,
        related_name='ratings',
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )

    vote = models.SmallIntegerField(
        'Голос',
        help_text='+1 или -1',
    )

    class Meta:
        db_table = 'lineup_ratings'
        verbose_name = 'рейтинг раскидки'
        # Уникальная пара: один пользователь = один голос на раскидку
        constraints = [
            models.UniqueConstraint(
                fields=['lineup', 'user'],
                name='unique_user_lineup_rating',
            )
        ]

    def __str__(self):
        return f'{self.user.username} → {self.lineup.title} ({self.vote})'


class Comment(TimeStampedModel):
    """
    Комментарий к раскидке.

    parent — для вложенных комментариев (ответы на комментарии).
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    lineup = models.ForeignKey(
        Lineup,
        on_delete=models.CASCADE,
        related_name='comments',
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
    )

    # parent = None → комментарий верхнего уровня
    # parent = Comment → ответ на комментарий
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
    )

    content = models.TextField(
        'Текст комментария',
    )

    class Meta:
        db_table = 'comments'
        verbose_name = 'комментарий'
        verbose_name_plural = 'комментарии'
        ordering = ['created_at']

    def __str__(self):
        return f'{self.user.username}: {self.content[:50]}...'


class Favorite(TimeStampedModel):
    """
    Избранное — пользователь добавил раскидку в избранное.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites',
    )

    lineup = models.ForeignKey(
        Lineup,
        on_delete=models.CASCADE,
        related_name='favorited_by',
    )

    class Meta:
        db_table = 'favorites'
        verbose_name = 'избранное'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'lineup'],
                name='unique_user_lineup_favorite',
            )
        ]

    def __str__(self):
        return f'{self.user.username} ♡ {self.lineup.title}'
