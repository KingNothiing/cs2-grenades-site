"""
Кастомная модель пользователя.

Мы наследуемся от AbstractUser — это базовый класс Django для пользователей.
У нас будут ВСЕ стандартные поля (username, password, is_staff...),
плюс свои собственные (avatar, role).

Зачем кастомная модель?
- Django позволяет ОДИН раз выбрать модель User для всего проекта
- Потом нельзя поменять — поэтому делаем сразу правильно
- В settings.py мы указали: AUTH_USER_MODEL = 'accounts.User'
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

from .managers import CustomUserManager


class User(AbstractUser):
    """
    Кастомная модель пользователя.

    Наследует от AbstractUser:
    - username (CharField, unique)
    - password (CharField, hashed)
    - is_active, is_staff, is_superuser
    - date_joined, last_login
    - Groups и Permissions (система прав Django)

    Добавляем свои поля:
    - email (обязательный, уникальный)
    - avatar (ImageField, необязательный)
    """

    # Переопределяем email — делаем обязательным и уникальным
    email = models.EmailField(_('email address'), unique=True)

    # Аватар — необязательное поле
    # upload_to — куда сохранять файлы (media/avatars/)
    # blank=True — поле может быть пустым в формах
    # null=True — в БД может быть NULL
    avatar = models.ImageField(
        _('аватар'),
        upload_to='avatars/',
        blank=True,
        null=True,
    )

    # Используем наш кастомный менеджер
    objects = CustomUserManager()

    # EMAIL_FIELD — какое поле считать email (для Django)
    EMAIL_FIELD = 'email'

    # USERNAME_FIELD — по какому полю входит пользователь
    # Мы указываем 'email', значит входим по email (не по username!)
    USERNAME_FIELD = 'email'

    # REQUIRED_FIELDS — какие поля обязательны при создании через createsuperuser
    # EMAIL_FIELD и password запрашиваются всегда — их не указываем
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'  # Имя таблицы в БД
        verbose_name = 'пользователь'
        verbose_name_plural = 'пользователи'

    def __str__(self):
        """
        Строковое представление пользователя.
        Когда Django показывает пользователя в админке — вызовется этот метод.
        """
        return self.username
