"""
Настройки для ЛОКАЛЬНОЙ разработки (development).

Наследуем base.py и переопределяем только то, что нужно для dev.
"""

from .base import *  # noqa: F401, F403

# DEBUG = True — показывать подробные ошибки
DEBUG = True

# Показывать SQL запросы в консоли (для отладки)
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        }
    },
    'loggers': {
        'django.db.backends': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
