from rest_framework.permissions import BasePermission

from apps.courses.models import CourseEnrollment
from apps.lessons.models import Lesson


class IsEnrolledInLessonCourseOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if getattr(request.user, "role", None) == "admin":
            return True
        lesson_id = view.kwargs.get("lesson_id")
        if not lesson_id:
            return False
        try:
            lesson = Lesson.objects.select_related("course").get(pk=lesson_id)
        except Lesson.DoesNotExist:
            return False
        return CourseEnrollment.objects.filter(
            user=request.user, course=lesson.course
        ).exists()
