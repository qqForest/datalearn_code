from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User
from apps.courses.models import Course, CourseEnrollment
from apps.lessons.models import CodeTask, Hint, Lesson


def _auth_as(client, user):
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")


class TestLessonList(APITestCase):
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
        self.lesson_published = Lesson.objects.create(
            course=self.course,
            title="Published Lesson",
            order=1,
            content_markdown="# Content",
            is_published=True,
        )
        self.lesson_unpublished = Lesson.objects.create(
            course=self.course,
            title="Unpublished Lesson",
            order=2,
            content_markdown="# Content",
            is_published=False,
        )
        CourseEnrollment.objects.create(user=self.student, course=self.course)

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_list_enrolled_success(self):
        self._auth_as(self.student)
        url = reverse("course-lesson-list", kwargs={"course_slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [l["title"] for l in response.data["results"]]
        self.assertIn("Published Lesson", titles)
        self.assertNotIn("Unpublished Lesson", titles)

    def test_list_unenrolled_forbidden(self):
        student2 = User.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="TestPass123!",
        )
        self._auth_as(student2)
        url = reverse("course-lesson-list", kwargs={"course_slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_unauthenticated_forbidden(self):
        url = reverse("course-lesson-list", kwargs={"course_slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_as_admin_success(self):
        self._auth_as(self.admin)
        url = reverse("course-lesson-list", kwargs={"course_slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [l["title"] for l in response.data["results"]]
        self.assertIn("Published Lesson", titles)

    def test_list_only_published_lessons(self):
        self._auth_as(self.student)
        url = reverse("course-lesson-list", kwargs={"course_slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [l["title"] for l in response.data["results"]]
        self.assertIn("Published Lesson", titles)
        self.assertNotIn("Unpublished Lesson", titles)


class TestLessonRetrieve(APITestCase):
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
        CodeTask.objects.create(
            lesson=self.lesson,
            description="Print hello",
            starter_code="print('')",
            expected_output="hello",
            language="python",
        )
        Hint.objects.create(
            lesson=self.lesson,
            order=1,
            text="Use print()",
        )
        CourseEnrollment.objects.create(user=self.student, course=self.course)

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_retrieve_enrolled_success(self):
        self._auth_as(self.student)
        url = reverse(
            "course-lesson-detail",
            kwargs={"course_slug": self.course.slug, "pk": self.lesson.pk},
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test Lesson")
        self.assertEqual(response.data["content_markdown"], "# Content")
        self.assertEqual(len(response.data["code_tasks"]), 1)
        self.assertEqual(response.data["code_tasks"][0]["description"], "Print hello")
        self.assertNotIn("test_code", response.data["code_tasks"][0])
        self.assertEqual(len(response.data["hints"]), 1)
        self.assertEqual(response.data["hints"][0]["text"], "Use print()")

    def test_retrieve_unenrolled_forbidden(self):
        student2 = User.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="TestPass123!",
        )
        self._auth_as(student2)
        url = reverse(
            "course-lesson-detail",
            kwargs={"course_slug": self.course.slug, "pk": self.lesson.pk},
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_retrieve_lesson_from_another_course_404(self):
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

        self._auth_as(self.student)
        url = reverse(
            "course-lesson-detail",
            kwargs={"course_slug": self.course.slug, "pk": other_lesson.pk},
        )
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
