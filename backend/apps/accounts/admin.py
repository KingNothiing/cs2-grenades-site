"""
Регистрация модели User в админке Django.

Админка — это готовый интерфейс для управления данными.
Django сам генерирует страницы для добавления/редактирования/удаления.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Настраиваем отображение пользователя в админке.

    list_display — какие колонки показывать в списке
    list_filter — фильтры справа
    search_fields — по каким полям искать
    """

    list_display = ('id', 'username', 'email', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('is_staff', 'is_active')
    search_fields = ('username', 'email')
    readonly_fields = ('date_joined', 'last_login')

    # Какие поля показывать при редактировании
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Персональные', {'fields': ('avatar',)}),
        ('Права', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Даты', {'fields': ('date_joined', 'last_login')}),
    )
