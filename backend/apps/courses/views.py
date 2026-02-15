from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.courses.models import Course, CourseEnrollment
from apps.courses.serializers import CourseDetailSerializer, CourseListSerializer
from apps.courses.permissions import IsAdminOrReadOnly
from apps.courses.filters import CourseFilter


class CourseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = CourseFilter
    lookup_field = "slug"

    def get_queryset(self):
        qs = Course.objects.select_related("author").prefetch_related("tags")
        if not (
            self.request.user.is_authenticated
            and getattr(self.request.user, "role", None) == "admin"
        ):
            qs = qs.filter(is_published=True)
        return qs

    def get_serializer_class(self):
        if self.action == "list":
            return CourseListSerializer
        return CourseDetailSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def enroll(self, request, slug=None):
        course = self.get_object()
        enrollment, created = CourseEnrollment.objects.get_or_create(
            user=request.user, course=course
        )
        if not created:
            return Response(
                {"detail": "Уже записаны."}, status=status.HTTP_409_CONFLICT
            )
        return Response({"detail": "Записаны."}, status=status.HTTP_201_CREATED)
