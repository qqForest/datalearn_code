from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from apps.users.models import User
from apps.users.permissions import IsAdmin, IsOwnerOrAdmin
from apps.users.serializers import (
    UserAdminUpdateSerializer,
    UserDetailSerializer,
    UserListSerializer,
    UserUpdateSerializer,
)
from apps.users.filters import UserFilter


class UserViewSet(viewsets.ModelViewSet):
    lookup_field = "id"
    filterset_class = UserFilter

    def get_queryset(self):
        return User.objects.filter(is_active=True)

    def get_serializer_class(self):
        if self.action == "list":
            return UserListSerializer
        if self.action in ("update", "partial_update", "me"):
            return UserUpdateSerializer
        return UserDetailSerializer

    def get_serializer(self, *args, **kwargs):
        instance = kwargs.get("instance") or (args[0] if args else None)
        if (
            self.action in ("update", "partial_update")
            and instance
            and self.request.user.role == "admin"
            and instance != self.request.user
        ):
            kwargs["context"] = self.get_serializer_context()
            return UserAdminUpdateSerializer(*args, **kwargs)
        return super().get_serializer(*args, **kwargs)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAdmin()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsOwnerOrAdmin()]
        return [IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        """Регистрация только через POST /api/auth/register/. Создание через API запрещено."""
        return Response(
            {"detail": "Метод не разрешён. Используйте POST /api/auth/register/."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    @action(detail=False, methods=["get", "put", "patch"], url_path="me")
    def me(self, request):
        if request.method == "GET":
            serializer = UserDetailSerializer(request.user)
            return Response(serializer.data)

        serializer = UserUpdateSerializer(
            request.user, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserDetailSerializer(request.user).data)
