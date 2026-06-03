from rest_framework import permissions
from .authentication import get_demo_user

class IsCreator(permissions.BasePermission):
    """Разрешает только пользователю-создателю (демо)"""
    def has_permission(self, request, view):
        return request.user == get_demo_user()

class IsModerator(permissions.BasePermission):
    """Заглушка для модератора – пока разрешаем тому же демо"""
    def has_permission(self, request, view):
        return request.user == get_demo_user()