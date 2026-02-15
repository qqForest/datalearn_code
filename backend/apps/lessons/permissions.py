from rest_framework.permissions import BasePermission

from apps.courses.models import Course, CourseEnrollment


class IsEnrolledOrAdmin(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if getattr(request.user, "role", None) == "admin":
            return True
        course_slug = view.kwargs.get("course_slug")
        if not course_slug:
            return False
        try:
            course = Course.objects.get(slug=course_slug)
        except Course.DoesNotExist:
            return False
        return CourseEnrollment.objects.filter(
            user=request.user, course=course
        ).exists()
