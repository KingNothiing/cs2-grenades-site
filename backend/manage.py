#!/usr/bin/env python
"""
Утилита командной строки для работы с Django проектом.

Этот файл создаётся автоматически при создании Django проекта.
Через него мы будем запускать:
  - python manage.py runserver       — запустить сервер
  - python manage.py makemigrations  — создать миграции БД
  - python manage.py migrate         — применить миграции
  - python manage.py createsuperuser — создать админа
  - python manage.py shell           — Django консоль
"""

import os
import sys

# Добавляем папку backend/ в PYTHONPATH, чтобы Django видел apps/
# Без этого Python не найдёт модуль apps.accounts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Главная функция — запускает команды Django."""
    # Указываем, какой файл настроек использовать
    # DJANGO_SETTINGS_MODULE — переменная окружения
    # 'config.settings.local' — наши dev настройки
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Не получается импортировать Django. Убедись, что он установлен "
            "и доступен в PYTHONPATH. Запусти: pip install django"
        ) from exc

    # sys.argv — аргументы командной строки
    # Например: python manage.py runserver → ['manage.py', 'runserver']
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
