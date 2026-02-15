from django.urls import path

from apps.progress.views import ProgressListView, SubmitLessonView

urlpatterns = [
    path("progress/", ProgressListView.as_view(), name="progress-list"),
    path(
        "lessons/<int:lesson_id>/submit/",
        SubmitLessonView.as_view(),
        name="lesson-submit",
    ),
]
