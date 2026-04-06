"""
Базовые настройки Django проекта.

Этот файл содержит ОБЩИЕ настройки для всех окружений (dev, production).
"""

import os
import sys
from pathlib import Path
from datetime import timedelta
from decouple import config

# ─────────────────────────────────────────────
# БАЗОВЫЕ ПУТИ
# ─────────────────────────────────────────────

# BASE_DIR — корневая папка проекта (backend/)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Добавляем backend/ (BASE_DIR) в PYTHONPATH
# Чтобы можно было импортировать: from apps.core.models
sys.path.insert(0, str(BASE_DIR))

# ─────────────────────────────────────────────
# СЕКРЕТЫ И БЕЗОПАСНОСТЬ
# ─────────────────────────────────────────────

# SECRET_KEY — секретный ключ Django (генерируется один раз)
# Хранится в .env файле, НЕ коммитим в Git!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-dev-key-change-in-production')

# DEBUG = True — режим разработки (показывает ошибки, автоперезагрузка)
# DEBUG = False — продакшн (скрывает ошибки, кеширует)
DEBUG = config('DEBUG', default=True, cast=bool)

# Какие домены разрешены (для безопасности)
# '*' — разрешить все (ТОЛЬКО для разработки!)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='*').split(',')

# ─────────────────────────────────────────────
# ПРИЛОЖЕНИЯ (INSTALLED_APPS)
# ─────────────────────────────────────────────

# Django видит только те приложения, что здесь перечислены.
# Порядок важен для некоторых операций (например, миграции).

DJANGO_APPS = [
    'django.contrib.admin',       # Админка (localhost:8000/admin)
    'django.contrib.auth',        # Система аутентификации
    'django.contrib.contenttypes',# Система типов контента
    'django.contrib.sessions',    # Сессии (корзины пользователей)
    'django.contrib.messages',    # Всплывающие сообщения
    'django.contrib.staticfiles', # Статические файлы (CSS, JS)
]

THIRD_PARTY_APPS = [
    'rest_framework',             # Django REST Framework (API)
    'rest_framework_simplejwt',   # JWT токены
    'djoser',                     # Готовая регистрация/авторизация
    'corsheaders',                # CORS (фронтенд → бэкенд)
    'django_filters',             # Фильтрация в API
]

LOCAL_APPS = [
    'apps.accounts',              # Пользователи
    'apps.maps_app',              # Карты (maps — зарезервировано)
    'apps.grenades',              # Типы гранат
    'apps.lineups',               # Раскидки
    'apps.core',                  # Общие утилиты
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ─────────────────────────────────────────────
# MIDDLEWARE
# ─────────────────────────────────────────────

# Middleware — это "слой" обработки каждого запроса.
# Работает как конвейер: запрос проходит через каждый слой.
# Порядок ВАЖЕН!

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',   # Безопасность
    'corsheaders.middleware.CorsMiddleware',            # CORS (должен быть первым!)
    'django.contrib.sessions.middleware.SessionMiddleware',  # Сессии
    'django.middleware.common.CommonMiddleware',        # Общие утилиты
    'django.middleware.csrf.CsrfViewMiddleware',        # CSRF защита
    'django.contrib.auth.middleware.AuthenticationMiddleware',  # Аутентификация
    'django.contrib.messages.middleware.MessageMiddleware',  # Сообщения
    'django.middleware.clickjacking.XFrameOptionsMiddleware',  # Clickjacking защита
]

# ─────────────────────────────────────────────
# URL И КОРНЕВОЙ МОДУЛЬ
# ─────────────────────────────────────────────

# Где лежит главный urls.py
ROOT_URLCONF = 'config.urls'

# ─────────────────────────────────────────────
# ШАБЛОНЫ (Templates)
# ─────────────────────────────────────────────

# Django может рендерить HTML страницы из шаблонов.
# Для API (REST) это не нужно, но админка использует шаблоны.

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Папка с HTML шаблонами
        'APP_DIRS': True,                  # Искать шаблоны в приложениях
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# ─────────────────────────────────────────────
# WSGI / ASGI
# ─────────────────────────────────────────────

# WSGI — интерфейс для веб-сервера (Gunicorn, uWSGI)
WSGI_APPLICATION = 'config.wsgi.application'

# ─────────────────────────────────────────────
# БАЗА ДАННЫХ
# ─────────────────────────────────────────────

# Для разработки — SQLite (не нужно ничего устанавливать)
# Для продакшна — PostgreSQL

DATABASES = {
    'default': {
        'ENGINE': config('DB_ENGINE', default='django.db.backends.sqlite3'),
        'NAME': config('DB_NAME', default=BASE_DIR / 'db.sqlite3'),
        'USER': config('DB_USER', default=''),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default=''),
        'PORT': config('DB_PORT', default=''),
    }
}

# ─────────────────────────────────────────────
# ВАЛИДАЦИЯ ПАРОЛЕЕЙ
# ─────────────────────────────────────────────

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ─────────────────────────────────────────────
# ЯЗЫК И ЧАСОВОЙ ПОЯС
# ─────────────────────────────────────────────

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True  # Интернационализация
USE_TZ = True    # Часовые пояса

# ─────────────────────────────────────────────
# СТАТИКА И МЕДИА
# ─────────────────────────────────────────────

# STATIC_URL — URL для статики (CSS, JS, картинки в шаблонах)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'  # Куда собирать статику для продакшна

# MEDIA_URL — URL для загруженных пользователями файлов
# MEDIA_ROOT — где они хранятся на диске
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ─────────────────────────────────────────────
# DEFAULT PRIMARY KEY
# ─────────────────────────────────────────────

# Какое поле использовать как ID по умолчанию
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ─────────────────────────────────────────────
# CUSTOM USER MODEL
# ─────────────────────────────────────────────

# Говорим Django использовать нашу модель User вместо стандартной.
# Формат: 'название_приложения.название_модели'
AUTH_USER_MODEL = 'accounts.User'

# ─────────────────────────────────────────────
# DJANGO REST FRAMEWORK НАСТРОЙКИ
# ─────────────────────────────────────────────

REST_FRAMEWORK = {
    # Авторизация через JWT токены
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),

    # Разрешения по умолчанию (можно переопределять во ViewSet)
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),

    # Пагинация — по 20 объектов на страницу
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,

    # Фильтрация
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
}

# ─────────────────────────────────────────────
# JWT НАСТРОЙКИ
# ─────────────────────────────────────────────

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),    # Access токен живёт 30 мин
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),       # Refresh токен — 7 дней
    'ROTATE_REFRESH_TOKENS': True,                      # При обновлении выдавать новый refresh
    'BLACKLIST_AFTER_ROTATION': False,                 # Не блокировать старые refresh (без Redis)
    'AUTH_HEADER_TYPES': ('Bearer',),                  # Заголовок: Authorization: Bearer <token>
}

# ─────────────────────────────────────────────
# DJOSER НАСТРОЙКИ
# ─────────────────────────────────────────────

# Djoser — готовая регистрация/авторизация
DJOSER = {
    'LOGIN_FIELD': 'email',               # Входим по email (не по username)
    'SEND_ACTIVATION_EMAIL': False,        # Не требовать подтверждение email (для dev)
    'PASSWORD_RESET_CONFIRM_URL': 'password/reset/{uid}/{token}',
    'SERIALIZERS': {
        'user_create': 'apps.accounts.serializers.UserCreateSerializer',
        'user': 'apps.accounts.serializers.UserSerializer',
        'current_user': 'apps.accounts.serializers.UserSerializer',
    },
}

# ─────────────────────────────────────────────
# CORS НАСТРОЙКИ
# ─────────────────────────────────────────────

# Разрешить фронтенду обращаться к API
# Для разработки — localhost:3000 (Next.js)
CORS_ALLOWED_ORIGINS = config(
    'CORS_ALLOWED_ORIGINS',
    default='http://localhost:3000,http://127.0.0.1:3000'
).split(',')

# Разрешить передачу credentials (cookies, токены)
CORS_ALLOW_CREDENTIALS = True
