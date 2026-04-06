"""
WSGI конфигурация — интерфейс для веб-сервера.

Этот файл нужен для:
- Запуска через runserver (режим разработки)
- Деплоя через Gunicorn/uWSGI (продакшн)
"""

import os

from django.core.wsgi import get_wsgi_application

# Указываем, какие настройки использовать
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')

# Получаем WSGI приложение
application = get_wsgi_application()
