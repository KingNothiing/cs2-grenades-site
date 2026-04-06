"""
Менеджеры для кастомной модели User.

Менеджер — это класс, который управляет запросами к БД.
Он определяет, как создаются пользователи (через createsuperuser, через форму).

У нас ДВА менеджера:
1. UserManager — обычный пользователь (без полей is_staff, is_superuser)
2. CustomUserManager — с методами create_user и create_superuser
"""

from django.contrib.auth.models import BaseUserManager


class CustomUserManager(BaseUserManager):
    """
    Кастомный менеджер для нашей модели User.

    Переопределяем стандартный менеджер, потому что у нас:
    - email — обязательное поле (уникальный идентификатор)
    - username — тоже есть, но не главный
    """

    def create_user(self, email, username, password=None, **extra_fields):
        """
        Создать обычного пользователя.

        email и username — обязательны.
        password — тоже обязателен.
        """
        if not email:
            raise ValueError('Email обязателен')
        if not username:
            raise ValueError('Username обязателен')

        # Нормализуем email (приводим к нижнему регистру)
        email = self.normalize_email(email)

        # Создаём объект пользователя
        user = self.model(email=email, username=username, **extra_fields)

        # Хэшируем пароль (НЕ храним в открытом виде!)
        user.set_password(password)

        # Сохраняем в БД
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        """
        Создать суперпользователя (админа).

        Это пользователь с is_staff=True и is_superuser=True.
        Он может заходить в админку Django (localhost:8000/admin).
        """
        # Дополнительные поля для суперпользователя
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        # Проверяем, что поля установлены правильно
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Суперпользователь должен иметь is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Суперпользователь должен иметь is_superuser=True')

        # Создаём обычного пользователя с дополнительными правами
        return self.create_user(email, username, password, **extra_fields)
