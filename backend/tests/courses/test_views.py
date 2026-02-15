from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User
from apps.courses.models import Course, CourseEnrollment, Tag


def _auth_as(client, user):
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")


class TestCourseList(APITestCase):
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
        self.published_course = Course.objects.create(
            title="Published Course",
            slug="published-course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )
        self.unpublished_course = Course.objects.create(
            title="Unpublished Course",
            slug="unpublished-course",
            description="Desc",
            author=self.admin,
            is_published=False,
        )

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_list_unauthenticated_sees_only_published(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("published-course", slugs)
        self.assertNotIn("unpublished-course", slugs)

    def test_list_as_student_sees_only_published(self):
        self._auth_as(self.student)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("published-course", slugs)
        self.assertNotIn("unpublished-course", slugs)

    def test_list_as_admin_sees_all(self):
        self._auth_as(self.admin)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("published-course", slugs)
        self.assertIn("unpublished-course", slugs)

    def test_list_pagination(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)


class TestCourseListFilters(APITestCase):
    url = reverse("course-list")

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        Course.objects.create(
            title="Python Beginner",
            slug="python-beginner",
            level="beginner",
            language="python",
            author=self.admin,
            is_published=True,
        )
        Course.objects.create(
            title="JS Advanced",
            slug="js-advanced",
            level="advanced",
            language="javascript",
            author=self.admin,
            is_published=True,
        )
        _auth_as(self.client, self.admin)

    def test_filter_by_level(self):
        response = self.client.get(self.url, {"level": "beginner"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("python-beginner", slugs)
        self.assertNotIn("js-advanced", slugs)

    def test_filter_by_language(self):
        response = self.client.get(self.url, {"language": "javascript"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("js-advanced", slugs)
        self.assertNotIn("python-beginner", slugs)

    def test_filter_by_search(self):
        response = self.client.get(self.url, {"search": "Python"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("python-beginner", slugs)
        self.assertNotIn("js-advanced", slugs)

    def test_filter_by_tags(self):
        tag = Tag.objects.create(name="web", slug="web")
        course = Course.objects.get(slug="python-beginner")
        course.tags.add(tag)
        response = self.client.get(self.url, {"tags": tag.id})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        slugs = [c["slug"] for c in response.data["results"]]
        self.assertIn("python-beginner", slugs)
        self.assertNotIn("js-advanced", slugs)


class TestCourseRetrieve(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        self.course = Course.objects.create(
            title="Test Course",
            slug="test-course",
            description="Description",
            author=self.admin,
            is_published=True,
        )

    def test_retrieve_success(self):
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test Course")
        self.assertEqual(response.data["slug"], "test-course")

    def test_retrieve_nonexistent_slug_returns_404(self):
        url = reverse("course-detail", kwargs={"slug": "nonexistent-slug"})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_unpublished_as_anon_returns_404(self):
        self.course.is_published = False
        self.course.save()
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_unpublished_as_admin_success(self):
        self.course.is_published = False
        self.course.save()
        _auth_as(self.client, self.admin)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["slug"], "test-course")


class TestCourseCreate(APITestCase):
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

    def test_create_success_as_admin(self):
        _auth_as(self.client, self.admin)
        data = {
            "title": "New Course",
            "slug": "new-course",
            "description": "Description",
            "level": "beginner",
            "language": "python",
        }
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "New Course")
        self.assertEqual(response.data["author"]["username"], "admin")
        self.assertTrue(Course.objects.filter(slug="new-course").exists())
        course = Course.objects.get(slug="new-course")
        self.assertEqual(course.author_id, self.admin.id)

    def test_create_invalid_data_returns_400(self):
        _auth_as(self.client, self.admin)
        data = {"title": "Ab", "slug": "ab"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("title", response.data)

    def test_create_as_student_forbidden(self):
        _auth_as(self.client, self.student)
        data = {"title": "New Course", "slug": "new-course"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(Course.objects.filter(slug="new-course").exists())

    def test_create_unauthenticated_returns_401(self):
        data = {"title": "New Course", "slug": "new-course"}
        response = self.client.post(self.url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(Course.objects.filter(slug="new-course").exists())


class TestCourseUpdate(APITestCase):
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
            title="Course",
            slug="course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )

    def test_update_put_as_admin_success(self):
        _auth_as(self.client, self.admin)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        data = {
            "title": "Updated Title",
            "slug": "course",
            "description": "New desc",
            "level": "intermediate",
            "language": "python",
            "is_published": True,
        }
        response = self.client.put(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated Title")
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Updated Title")

    def test_update_patch_as_admin_success(self):
        _auth_as(self.client, self.admin)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        data = {"description": "Patched description"}
        response = self.client.patch(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["description"], "Patched description")
        self.course.refresh_from_db()
        self.assertEqual(self.course.description, "Patched description")

    def test_update_as_student_forbidden(self):
        _auth_as(self.client, self.student)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        data = {"title": "Hacked"}
        response = self.client.patch(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.course.refresh_from_db()
        self.assertEqual(self.course.title, "Course")

    def test_update_read_only_author_ignored(self):
        _auth_as(self.client, self.admin)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        data = {"title": "Title", "slug": "course", "author": self.student.id}
        response = self.client.patch(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.course.refresh_from_db()
        self.assertEqual(self.course.author_id, self.admin.id)


class TestCourseDelete(APITestCase):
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
            title="To Delete",
            slug="to-delete",
            author=self.admin,
            is_published=True,
        )

    def test_delete_as_admin_success(self):
        _auth_as(self.client, self.admin)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Course.objects.filter(slug="to-delete").exists())

    def test_delete_as_student_forbidden(self):
        _auth_as(self.client, self.student)
        url = reverse("course-detail", kwargs={"slug": self.course.slug})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Course.objects.filter(slug="to-delete").exists())


class TestCourseEnroll(APITestCase):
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
            title="Enroll Course",
            slug="enroll-course",
            description="Desc",
            author=self.admin,
            is_published=True,
        )

    def _auth_as(self, user):
        _auth_as(self.client, user)

    def test_enroll_success(self):
        self._auth_as(self.student)
        url = reverse("course-enroll", kwargs={"slug": self.course.slug})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["detail"], "Записаны.")
        self.assertTrue(
            CourseEnrollment.objects.filter(
                user=self.student, course=self.course
            ).exists()
        )

    def test_enroll_already_enrolled(self):
        CourseEnrollment.objects.create(user=self.student, course=self.course)
        self._auth_as(self.student)
        url = reverse("course-enroll", kwargs={"slug": self.course.slug})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data["detail"], "Уже записаны.")

    def test_enroll_unauthenticated(self):
        url = reverse("course-enroll", kwargs={"slug": self.course.slug})
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
