from unittest.mock import MagicMock, patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.courses.models import Course, CourseEnrollment
from apps.lessons.models import CodeTask, Lesson
from apps.progress.models import Achievement, UserAchievement, UserProgress
from apps.users.models import User


def _auth_as(client, user):
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")


@patch("apps.progress.views.run_user_code")
class TestSubmitLesson(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )
        self.course = Course.objects.create(
            title="Test Course",
            slug="test-course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Test Lesson",
            order=1,
            content_markdown="# Content",
            is_published=True,
        )
        self.code_task = CodeTask.objects.create(
            lesson=self.lesson,
            description="Print hello",
            starter_code="print('')",
            expected_output="hello",
            language="python",
        )
        CourseEnrollment.objects.create(user=self.student, course=self.course)

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_submit_success_passed(self, mock_run):
        mock_result = MagicMock()
        mock_result.get.return_value = {
            "stdout": "hello",
            "stderr": "",
            "status": "ok",
        }
        mock_run.apply_async.return_value = mock_result

        self._auth_as(self.student)
        url = reverse("lesson-submit", kwargs={"lesson_id": self.lesson.pk})
        response = self.client.post(url, {"code": "print('hello')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["passed"])
        self.assertEqual(response.data["status"], "completed")
        self.assertEqual(response.data["stdout"], "hello")
        self.assertEqual(response.data["run_status"], "ok")

        progress = UserProgress.objects.get(user=self.student, lesson=self.lesson)
        self.assertEqual(progress.status, "completed")
        self.assertIsNotNone(progress.completed_at)
        self.assertEqual(progress.submitted_code, "print('hello')")

    def test_submit_success_not_passed(self, mock_run):
        mock_result = MagicMock()
        mock_result.get.return_value = {
            "stdout": "wrong",
            "stderr": "",
            "status": "ok",
        }
        mock_run.apply_async.return_value = mock_result

        self._auth_as(self.student)
        url = reverse("lesson-submit", kwargs={"lesson_id": self.lesson.pk})
        response = self.client.post(url, {"code": "print('wrong')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["passed"])
        self.assertEqual(response.data["status"], "in_progress")

        progress = UserProgress.objects.get(user=self.student, lesson=self.lesson)
        self.assertEqual(progress.status, "in_progress")
        self.assertIsNone(progress.completed_at)

    def test_submit_unauthenticated(self, mock_run):
        url = reverse("lesson-submit", kwargs={"lesson_id": self.lesson.pk})
        response = self.client.post(url, {"code": "print('hello')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        mock_run.apply_async.assert_not_called()

    def test_submit_not_enrolled_forbidden(self, mock_run):
        student2 = User.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="TestPass123!",
        )
        self._auth_as(student2)
        url = reverse("lesson-submit", kwargs={"lesson_id": self.lesson.pk})
        response = self.client.post(url, {"code": "print('hello')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        mock_run.apply_async.assert_not_called()

    def test_submit_lesson_not_found(self, mock_run):
        self._auth_as(self.student)
        url = reverse("lesson-submit", kwargs={"lesson_id": 99999})
        response = self.client.post(url, {"code": "print('hello')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        mock_run.apply_async.assert_not_called()

    def test_submit_no_code_task_400(self, mock_run):
        lesson_no_task = Lesson.objects.create(
            course=self.course,
            title="No Task Lesson",
            order=2,
            is_published=True,
        )
        self._auth_as(self.student)
        url = reverse("lesson-submit", kwargs={"lesson_id": lesson_no_task.pk})
        response = self.client.post(url, {"code": "print(1)"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        mock_run.apply_async.assert_not_called()

    def test_submit_multiple_tasks_no_code_task_id_400(self, mock_run):
        CodeTask.objects.create(
            lesson=self.lesson,
            description="Second task",
            starter_code="",
            expected_output="x",
            language="python",
        )
        self._auth_as(self.student)
        url = reverse("lesson-submit", kwargs={"lesson_id": self.lesson.pk})
        response = self.client.post(url, {"code": "print('hello')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        mock_run.apply_async.assert_not_called()

    def test_submit_run_timeout_504(self, mock_run):
        mock_run.apply_async.return_value.get.side_effect = Exception("Timed out")

        self._auth_as(self.student)
        url = reverse("lesson-submit", kwargs={"lesson_id": self.lesson.pk})
        response = self.client.post(url, {"code": "print('hello')"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_504_GATEWAY_TIMEOUT)
        self.assertIn("detail", response.data)
        self.assertFalse(UserProgress.objects.filter(
            user=self.student, lesson=self.lesson, status="completed"
        ).exists())


class TestProgressList(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )
        self.course = Course.objects.create(
            title="Test Course",
            slug="test-course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Test Lesson",
            order=1,
            is_published=True,
        )
        CourseEnrollment.objects.create(user=self.student, course=self.course)

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_progress_list_success(self):
        UserProgress.objects.create(
            user=self.student,
            lesson=self.lesson,
            status="in_progress",
        )
        self._auth_as(self.student)
        url = reverse("progress-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 1)
        item = response.data["results"][0]
        self.assertEqual(item["status"], "in_progress")
        self.assertEqual(item["lesson"]["id"], self.lesson.id)
        self.assertEqual(item["lesson"]["title"], "Test Lesson")
        self.assertEqual(item["course"]["slug"], "test-course")

    def test_progress_list_empty(self):
        self._auth_as(self.student)
        url = reverse("progress-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertEqual(len(response.data["results"]), 0)

    def test_progress_list_unauthenticated(self):
        url = reverse("progress-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_progress_list_filter_by_course(self):
        other_course = Course.objects.create(
            title="Other Course",
            slug="other-course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )
        other_lesson = Lesson.objects.create(
            course=other_course,
            title="Other Lesson",
            order=1,
            is_published=True,
        )
        UserProgress.objects.create(
            user=self.student,
            lesson=self.lesson,
            status="in_progress",
        )
        UserProgress.objects.create(
            user=self.student,
            lesson=other_lesson,
            status="completed",
        )
        self._auth_as(self.student)
        url = reverse("progress-list")
        response = self.client.get(url, {"course": "test-course"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["course"]["slug"], "test-course")


class TestAchievementList(APITestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_achievement_list_success(self):
        self._auth_as(self.student)
        url = reverse("achievement-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        results = response.data["results"]
        self.assertGreaterEqual(len(results), 2)
        for item in results:
            self.assertIn("id", item)
            self.assertIn("title", item)
            self.assertIn("description", item)
            self.assertIn("icon", item)
            self.assertIn("earned", item)
            self.assertIn("earned_at", item)
            self.assertIsInstance(item["earned"], bool)

    def test_achievement_list_unauthenticated(self):
        url = reverse("achievement-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


@patch("apps.progress.views.run_user_code")
class TestAchievementSignals(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )
        self.course = Course.objects.create(
            title="Test Course",
            slug="test-course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title="Test Lesson",
            order=1,
            content_markdown="# Content",
            is_published=True,
        )
        self.code_task = CodeTask.objects.create(
            lesson=self.lesson,
            description="Print hello",
            starter_code="print('')",
            expected_output="hello",
            language="python",
        )

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_first_course_achievement_on_enroll(self, mock_run):
        self._auth_as(self.student)
        url = reverse("course-enroll", kwargs={"slug": self.course.slug})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        first_course = Achievement.objects.filter(
            condition__type="first_course"
        ).first()
        self.assertIsNotNone(first_course)
        self.assertTrue(
            UserAchievement.objects.filter(
                user=self.student, achievement=first_course
            ).exists()
        )

    def test_first_lesson_achievement_on_first_completed(self, mock_run):
        mock_run.apply_async.return_value.get.return_value = {
            "stdout": "hello",
            "stderr": "",
            "status": "ok",
        }
        CourseEnrollment.objects.create(user=self.student, course=self.course)
        self._auth_as(self.student)
        submit_url = reverse(
            "lesson-submit", kwargs={"lesson_id": self.lesson.pk}
        )
        response = self.client.post(
            submit_url, {"code": "print('hello')"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["passed"])
        first_lesson = Achievement.objects.filter(
            condition__type="first_lesson"
        ).first()
        self.assertIsNotNone(first_lesson)
        self.assertTrue(
            UserAchievement.objects.filter(
                user=self.student, achievement=first_lesson
            ).exists()
        )

    def test_no_duplicate_achievement_on_second_enroll(self, mock_run):
        CourseEnrollment.objects.create(user=self.student, course=self.course)
        first_course = Achievement.objects.filter(
            condition__type="first_course"
        ).first()
        self.assertIsNotNone(first_course)
        count_before = UserAchievement.objects.filter(
            user=self.student, achievement=first_course
        ).count()
        self._auth_as(self.student)
        url = reverse("course-enroll", kwargs={"slug": self.course.slug})
        self.client.post(url)
        count_after = UserAchievement.objects.filter(
            user=self.student, achievement=first_course
        ).count()
        self.assertEqual(count_before, count_after)
        self.assertEqual(count_after, 1)
