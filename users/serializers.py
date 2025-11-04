from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    # Сериализатор для регистрации пользователя.
    # Проверяет совпадение паролей и уникальность email.
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password', 'password2']
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def validate_email(self, value):
        #Проверка, что email ещё не зарегистрирован
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Пользователь с таким email уже существует.")
        return value

    def validate(self, data):
        # Проверка совпадения паролей
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Пароли не совпадают."})
        return data

    def create(self, validated_data):
        # Создание пользователя после успешной валидации
        validated_data.pop('password2')
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user


class UserSerializer(serializers.ModelSerializer):
    # Отображение профиля пользователя (чтение).
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'is_active', 'created_at']


class UserUpdateSerializer(serializers.ModelSerializer):

    # Сериализатор для обновления профиля пользователя.
    class Meta:
        model = User
        fields = ['first_name', 'last_name']
