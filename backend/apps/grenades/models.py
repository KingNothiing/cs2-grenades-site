"""
Модель типа гранаты (smoke, flash, molotov, HE, decoy).
"""

import uuid
from django.db import models
from apps.core.models import TimeStampedModel


class GrenadeType(TimeStampedModel):
    """
    Тип гранаты.

    Поля:
    - id: UUID
    - name: техническое имя (smoke, flash, molly, he, decoy)
    - display_name: красивое имя (Smoke, Flashbang, Molotov...)
    - icon: иконка гранаты
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    name = models.CharField(
        'Название (slug)',
        max_length=50,
        unique=True,
        help_text='Пример: smoke, flash, molly, he, decoy',
    )

    display_name = models.CharField(
        'Отображаемое название',
        max_length=50,
        help_text='Пример: Smoke, Flashbang, Molotov',
    )

    icon = models.ImageField(
        'Иконка',
        upload_to='grenade_icons/',
        blank=True,
        null=True,
    )

    class Meta:
        db_table = 'grenade_types'
        verbose_name = 'тип гранаты'
        verbose_name_plural = 'типы гранат'
        ordering = ['display_name']

    def __str__(self):
        return self.display_name
