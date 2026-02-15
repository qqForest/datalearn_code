from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.lessons.models import Lesson
from apps.lessons.serializers import LessonDetailSerializer, LessonListSerializer
from apps.lessons.permissions import IsEnrolledOrAdmin


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsAuthenticated, IsEnrolledOrAdmin]

    def get_queryset(self):
        course_slug = self.kwargs.get("course_slug")
        return (
            Lesson.objects.filter(course__slug=course_slug, is_published=True)
            .select_related("course")
            .prefetch_related("code_tasks", "hints")
        )

    def get_serializer_class(self):
        if self.action == "list":
            return LessonListSerializer
        return LessonDetailSerializer
