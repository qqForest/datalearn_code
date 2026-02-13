from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.courses.models import Course, CourseEnrollment, Tag
from apps.users.models import User


class TestCourseViewSet(APITestCase):
    url = reverse("course-list")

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
        self.tag_py = Tag.objects.create(name="Python", slug="python")
        self.course = Course.objects.create(
            title="Курс Python",
            slug="kurs-python",
            description="Описание",
            author=self.admin,
            level="beginner",
            language="python",
            is_published=True,
        )
        self.course.tags.add(self.tag_py)
        self.course_unpublished = Course.objects.create(
            title="Черновик",
            slug="chernovik",
            author=self.admin,
            is_published=False,
        )

    def _auth_as(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_list_success(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        ids = [c["id"] for c in response.data["results"]]
        self.assertIn(self.course.id, ids)
        self.assertNotIn(self.course_unpublished.id, ids)

    def test_list_pagination(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)

    def test_list_filter_level(self):
        response = self.client.get(self.url, {"level": "beginner"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for c in response.data["results"]:
            self.assertEqual(c["level"], "beginner")

    def test_list_filter_language(self):
        response = self.client.get(self.url, {"language": "python"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        for c in response.data["results"]:
            self.assertEqual(c["language"], "python")

    def test_list_filter_search(self):
        response = self.client.get(self.url, {"search": "Python"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)
        self.assertIn("Python", response.data["results"][0]["title"])

    def test_list_as_admin_sees_all(self):
        self._auth_as(self.admin)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [c["id"] for c in response.data["results"]]
        self.assertIn(self.course.id, ids)
        self.assertIn(self.course_unpublished.id, ids)

    def test_retrieve_success(self):
        url = reverse("course-detail", kwargs={"id": self.course.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Курс Python")
        self.assertEqual(response.data["slug"], "kurs-python")
        self.assertIn("author", response.data)
        self.assertIn("lessons_count", response.data)

    def test_retrieve_404(self):
        url = reverse("course-detail", kwargs={"id": 99999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_unpublished_404_for_anonymous(self):
        url = reverse("course-detail", kwargs={"id": self.course_unpublished.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_unpublished_200_for_admin(self):
        self._auth_as(self.admin)
        url = reverse("course-detail", kwargs={"id": self.course_unpublished.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_success(self):
        self._auth_as(self.admin)
        data = {
            "title": "Новый курс",
            "slug": "novyy-kurs",
            "description": "Описание",
            "level": "intermediate",
            "language": "javascript",
            "is_published": False,
        }
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "Новый курс")
        self.assertTrue(Course.objects.filter(slug="novyy-kurs").exists())
        created = Course.objects.get(slug="novyy-kurs")
        self.assertEqual(created.author, self.admin)

    def test_create_as_student_forbidden(self):
        self._auth_as(self.student)
        data = {
            "title": "Новый курс",
            "slug": "novyy-kurs",
            "level": "beginner",
            "language": "python",
        }
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_unauthenticated_forbidden(self):
        data = {
            "title": "Новый курс",
            "slug": "novyy-kurs",
            "level": "beginner",
            "language": "python",
        }
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_missing_title(self):
        self._auth_as(self.admin)
        data = {
            "slug": "bez-zagolovka",
            "level": "beginner",
            "language": "python",
        }
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_title_too_short(self):
        self._auth_as(self.admin)
        data = {
            "title": "ab",
            "slug": "short",
            "level": "beginner",
            "language": "python",
        }
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_success(self):
        self._auth_as(self.admin)
        url = reverse("course-detail", kwargs={"id": self.course.id})
        data = {"title": "Обновлённый курс", "slug": "kurs-python"}
        response = self.client.put(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Обновлённый курс")
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Обновлённый курс")

    def test_partial_update_success(self):
        self._auth_as(self.admin)
        url = reverse("course-detail", kwargs={"id": self.course.id})
        data = {"description": "Новое описание"}
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.course.refresh_from_db()
        self.assertEqual(self.course.description, "Новое описание")

    def test_update_as_student_forbidden(self):
        self._auth_as(self.student)
        url = reverse("course-detail", kwargs={"id": self.course.id})
        data = {"title": "Взлом"}
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_success(self):
        self._auth_as(self.admin)
        url = reverse("course-detail", kwargs={"id": self.course.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Course.objects.filter(id=self.course.id).exists())

    def test_delete_as_student_forbidden(self):
        self._auth_as(self.student)
        url = reverse("course-detail", kwargs={"id": self.course.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_enroll_success(self):
        self._auth_as(self.student)
        url = reverse("course-enroll", kwargs={"id": self.course.id})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            CourseEnrollment.objects.filter(
                user=self.student, course=self.course
            ).exists()
        )

    def test_enroll_already_enrolled_409(self):
        CourseEnrollment.objects.create(user=self.student, course=self.course)
        self._auth_as(self.student)
        url = reverse("course-enroll", kwargs={"id": self.course.id})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertIn("detail", response.data)

    def test_enroll_unauthenticated_401(self):
        url = reverse("course-enroll", kwargs={"id": self.course.id})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
