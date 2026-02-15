from rest_framework import viewsets

from apps.courses.models import Course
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
