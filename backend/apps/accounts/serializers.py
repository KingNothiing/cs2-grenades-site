"""
DRF Serializers для модели User.

Serializer — это "переводчик" между Django моделями и JSON.
Он делает два дела:
1. Модель → JSON (когда отправляем данные клиенту)
2. JSON → Модель (когда клиент присылает данные, проверяем и сохраняем)

djoser использует эти serializers для регистрации и авторизации.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer для чтения/обновления пользователя.

    read_only=True — поле нельзя изменить через этот serializer.
    """

    class Meta:
        model = User
        # Какие поля показывать
        fields = ('id', 'username', 'email', 'avatar', 'date_joined')
        # read_only — нельзя редактировать
        read_only_fields = ('id', 'email', 'date_joined')


class UserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer для РЕГИСТРАЦИИ нового пользователя.

    write_only=True — поле используется только при записи (не показываем в ответе).
    Пароль никогда не отправляем клиенту в открытом виде!
    """

    # password — write_only, чтобы не показывать хэш пароля в ответе API
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'avatar')

    def create(self, validated_data):
        """
        Переопределяем создание пользователя.

        Вместо User.objects.create() используем set_password(),
        чтобы пароль захэшировался.
        """
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data['username'],
            password=validated_data['password'],
        )

        # Если передан аватар — сохраняем
        if 'avatar' in validated_data:
            user.avatar = validated_data['avatar']
            user.save()

        return user
