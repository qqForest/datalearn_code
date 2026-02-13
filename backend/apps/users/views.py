from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.users.models import User
from apps.users.permissions import IsAdmin, IsOwnerOrAdmin
from apps.users.serializers import (
    UserDetailSerializer,
    UserListSerializer,
    UserUpdateSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    lookup_field = "id"

    def get_queryset(self):
        return User.objects.filter(is_active=True)

    def get_serializer_class(self):
        if self.action == "list":
            return UserListSerializer
        if self.action in ("update", "partial_update", "me"):
            return UserUpdateSerializer
        return UserDetailSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAdmin()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsOwnerOrAdmin()]
        return [IsAuthenticated()]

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
