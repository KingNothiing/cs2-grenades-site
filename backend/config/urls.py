"""
Главный URL роутинг проекта.

Здесь мы подключаем все API роуты и админку.
Когда запрос приходит на сервер, Django смотрит сюда и решает,
какому приложению его отдать.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Админка — localhost:8000/admin
    path('admin/', admin.site.urls),

    # API v1 — все endpoints начинаются с /api/v1/
    path('api/v1/', include('config.api_urls')),
]

# В режиме разработки отдаём медиа файлы через Django
# На продакшне это делает Nginx/Apache
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
