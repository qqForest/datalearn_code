from django.conf import settings
from django.db.models import Prefetch, Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.code_runner.tasks import run_user_code
from apps.lessons.models import CodeTask, Lesson
from apps.progress.models import Achievement, UserAchievement, UserProgress
from apps.progress.permissions import IsEnrolledInLessonCourseOrAdmin
from apps.progress.serializers import (
    AchievementListSerializer,
    SubmitLessonResponseSerializer,
    SubmitLessonSerializer,
    UserProgressListSerializer,
)
from apps.progress.services import output_matches


class SubmitLessonView(APIView):
    permission_classes = [IsAuthenticated, IsEnrolledInLessonCourseOrAdmin]
    serializer_class = SubmitLessonSerializer

    @extend_schema(
        request=SubmitLessonSerializer,
        responses={
            200: SubmitLessonResponseSerializer,
            400: None,
            404: None,
            503: None,
            504: None,
        },
    )
    def post(self, request, lesson_id):
        try:
            lesson = Lesson.objects.get(pk=lesson_id)
        except Lesson.DoesNotExist:
            return Response(
                {"detail": "Урок не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = SubmitLessonSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        code = serializer.validated_data["code"]
        code_task_id = serializer.validated_data.get("code_task_id")

        tasks = list(lesson.code_tasks.all())
        if not tasks:
            return Response(
                {"detail": "У урока нет задания с кодом."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(tasks) > 1 and code_task_id is None:
            return Response(
                {"detail": "Укажите code_task_id для выбора задания."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(tasks) == 1:
            code_task = tasks[0]
        else:
            code_task = next((t for t in tasks if t.id == code_task_id), None)
            if code_task is None:
                return Response(
                    {"detail": "Задание с указанным code_task_id не найдено для этого урока."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        timeout = getattr(settings, "CODE_RUNNER_TIMEOUT_SECONDS", 10) + 2
        try:
            result = run_user_code.apply_async(args=[code, code_task.language])
            data = result.get(timeout=timeout)
        except Exception as e:
            err = str(e).lower()
            if "timeout" in err or "timed out" in err:
                return Response(
                    {"detail": "Превышено время ожидания выполнения кода."},
                    status=status.HTTP_504_GATEWAY_TIMEOUT,
                )
            return Response(
                {"detail": "Сервис выполнения кода временно недоступен."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        run_status = data.get("status", "error")
        stdout = data.get("stdout", "")
        stderr = data.get("stderr", "")
        passed = run_status == "ok" and output_matches(code_task.expected_output, stdout)

        progress, _ = UserProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
            defaults={"status": "not_started"},
        )
        progress.submitted_code = code
        progress.status = "completed" if passed else "in_progress"
        if passed:
            progress.completed_at = timezone.now()
        else:
            progress.completed_at = None
        progress.save(update_fields=["submitted_code", "status", "completed_at", "updated_at"])

        return Response(
            {
                "passed": passed,
                "status": progress.status,
                "stdout": stdout,
                "stderr": stderr,
                "run_status": run_status,
            },
            status=status.HTTP_200_OK,
        )


class ProgressListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = UserProgressListSerializer
    queryset = UserProgress.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UserProgress.objects.none()
        qs = UserProgress.objects.filter(user=self.request.user).select_related(
            "lesson", "lesson__course"
        )
        course = self.request.query_params.get("course")
        if course:
            try:
                course_id = int(course)
                qs = qs.filter(
                    Q(lesson__course__slug=course) | Q(lesson__course_id=course_id)
                )
            except ValueError:
                qs = qs.filter(lesson__course__slug=course)
        return qs.order_by("-updated_at")


class AchievementListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AchievementListSerializer
    queryset = Achievement.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Achievement.objects.none()
        user = self.request.user
        return Achievement.objects.prefetch_related(
            Prefetch(
                "users",
                queryset=UserAchievement.objects.filter(user=user),
            )
        ).all()
