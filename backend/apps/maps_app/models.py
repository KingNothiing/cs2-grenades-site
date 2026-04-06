"""
Модель карты (dust2, mirage, inferno, nuke, ancient...).

Каждая карта — это отдельная запись в БД.
К карте привязаны раскидки (lineups).
"""

import uuid
from django.db import models
from apps.core.models import TimeStampedModel


class Map(TimeStampedModel):
    """
    Модель карты CS2.

    Поля:
    - id: UUID (уникальный идентификатор)
    - name: короткое имя (dust2, mirage...) — для URL и фильтров
    - display_name: красивое имя (Dust II, Mirage...) — для отображения
    - image: изображение карты
    - is_active: активна ли карта в текущем пуле
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    name = models.CharField(
        'Название (slug)',
        max_length=50,
        unique=True,
        help_text='Пример: dust2, mirage, inferno',
    )

    display_name = models.CharField(
        'Отображаемое название',
        max_length=50,
        help_text='Пример: Dust II, Mirage, Inferno',
    )

    image = models.ImageField(
        'Изображение карты',
        upload_to='map_images/',
        blank=True,
        null=True,
    )

    is_active = models.BooleanField(
        'Активна',
        default=True,
        help_text='Если False — карта не показывается на сайте',
    )

    class Meta:
        db_table = 'maps'
        verbose_name = 'карта'
        verbose_name_plural = 'карты'
        ordering = ['display_name']  # Сортировка по умолчанию

    def __str__(self):
        """Строковое представление — отображается в админке."""
        return self.display_name
