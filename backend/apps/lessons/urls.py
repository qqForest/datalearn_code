from django.urls import path

from apps.lessons.views import LessonViewSet

urlpatterns = [
    path(
        "courses/<slug:course_slug>/lessons/",
        LessonViewSet.as_view({"get": "list"}),
        name="course-lesson-list",
    ),
    path(
        "courses/<slug:course_slug>/lessons/<int:pk>/",
        LessonViewSet.as_view({"get": "retrieve"}),
        name="course-lesson-detail",
    ),
]
