from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import RegisterSerializer, UserSerializer, UserUpdateSerializer
from .models import User
from django.contrib.auth import authenticate

# Вспомогательная функция для простого временного аутентификатора
def get_user_from_header(request):

    # Временный способ идентификации пользователя для разработки:
    # берем email из заголовка X-User-Email и ищем активного пользователя.
    # Если заголовок не передан либо пользователь не найден/неактивен -> None.

    email = request.headers.get('X-User-Email')
    if not email:
        return None
    try:
        user = User.objects.get(email=email, is_active=True)
        return user
    except User.DoesNotExist:
        return None


class RegisterAPIView(APIView):

    # POST /api/auth/register/
    # Регистрация нового пользователя.

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            data = UserSerializer(user).data
            return Response(data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginAPIView(APIView):

    # POST /api/auth/login/
    # Проверяем email + password.

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        if not email or not password:
            return Response({"detail": "Email and password required."}, status=status.HTTP_400_BAD_REQUEST)

        # используем стандартную authenticate (наш User имеет USERNAME_FIELD='email')
        user = authenticate(request, username=email, password=password)
        if user is None or not user.is_active:
            return Response({"detail": "Invalid credentials or inactive user."}, status=status.HTTP_401_UNAUTHORIZED)

        # Здесь позже мы вернём реальные токены.
        return Response({
            "access": None,   # сюда позже будет JWT access token
            "refresh": None,  # сюда позже будет refresh token
            "user": UserSerializer(user).data
        }, status=status.HTTP_200_OK)


class LogoutAPIView(APIView):

    # POST /api/auth/logout/
    # Временно: просто возвращаем 204.

    def post(self, request):
        # Позже: получить refresh token и занести jti в blacklist.
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeAPIView(APIView):

    # GET / PATCH / DELETE для текущего пользователя.
    # Временная авторизация: user определяется по X-User-Email header

    def get(self, request):
        user = get_user_from_header(request)
        if not user:
            return Response({"detail": "Authentication credentials were not provided or invalid."}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(UserSerializer(user).data)

    def patch(self, request):
        user = get_user_from_header(request)
        if not user:
            return Response({"detail": "Authentication credentials were not provided or invalid."}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(UserSerializer(user).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):

        # Мягкое удаление: is_active=False + возвращаем 204.
        # (Позже: здесь нужно будет также инвалидировать refresh token)

        user = get_user_from_header(request)
        if not user:
            return Response({"detail": "Authentication credentials were not provided or invalid."}, status=status.HTTP_401_UNAUTHORIZED)
        user.is_active = False
        user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
