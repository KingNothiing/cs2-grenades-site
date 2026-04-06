"""
Базовая абстрактная модель для всех моделей проекта.

Вместо того чтобы писать created_at и updated_at в каждую модель,
мы создаём одну базовую модель и наследуем все остальные от неё.

Это называется DRY — Don't Repeat Yourself (не повторяйся).
"""

from django.db import models


class TimeStampedModel(models.Model):
    """
    Абстрактная модель с полями created_at и updated_at.

    abstract = True означает, что Django НЕ создаст таблицу для этой модели.
    Вместо этого, поля добавятся в таблицы моделей-наследников.

    Пример:
        class Map(TimeStampedModel):  → таблица maps_app_map будет иметь created_at и updated_at
            name = models.CharField(...)
    """

    created_at = models.DateTimeField(
        'Дата создания',
        auto_now_add=True,  # Устанавливается ОДИН раз при создании
        editable=False,     # Нельзя редактировать
    )

    updated_at = models.DateTimeField(
        'Дата обновления',
        auto_now=True,      # Обновляется при КАЖДОМ сохранении
        editable=False,
    )

    class Meta:
        abstract = True  # Не создавать таблицу для этой модели
