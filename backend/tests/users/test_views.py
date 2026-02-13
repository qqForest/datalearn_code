from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User


class TestUserMe(APITestCase):
    url = reverse("user-me")

    def setUp(self):
        self.student = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
            bio="Студент",
        )
        refresh = RefreshToken.for_user(self.student)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_get_me(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "student")
        self.assertEqual(response.data["email"], "student@example.com")
        self.assertEqual(response.data["bio"], "Студент")

    def test_get_me_unauthenticated(self):
        self.client.credentials()
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_me(self):
        data = {"bio": "Новое описание", "first_name": "Иван"}
        response = self.client.put(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["bio"], "Новое описание")
        self.assertEqual(response.data["first_name"], "Иван")

    def test_patch_me(self):
        data = {"bio": "Обновлено"}
        response = self.client.patch(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["bio"], "Обновлено")
        self.assertEqual(response.data["username"], "student")

    def test_update_me_cannot_change_role(self):
        """UserUpdateSerializer не содержит поле role — оно игнорируется."""
        data = {"bio": "Хак", "role": "admin"}
        response = self.client.patch(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.student.refresh_from_db()
        self.assertEqual(self.student.role, "student")


class TestUserList(APITestCase):
    url = reverse("user-list")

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

    def _auth_as(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_list_as_admin(self):
        self._auth_as(self.admin)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usernames = [u["username"] for u in response.data["results"]]
        self.assertIn("admin", usernames)
        self.assertIn("student", usernames)

    def test_list_as_student_forbidden(self):
        self._auth_as(self.student)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_unauthenticated(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_excludes_inactive(self):
        User.objects.create_user(
            username="inactive",
            email="inactive@example.com",
            password="TestPass123!",
            is_active=False,
        )
        self._auth_as(self.admin)
        response = self.client.get(self.url)

        usernames = [u["username"] for u in response.data["results"]]
        self.assertNotIn("inactive", usernames)


class TestUserRetrieve(APITestCase):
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

    def _auth_as(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_retrieve_as_admin(self):
        self._auth_as(self.admin)
        url = reverse("user-detail", kwargs={"id": self.student.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "student")

    def test_retrieve_as_student_forbidden(self):
        self._auth_as(self.student)
        url = reverse("user-detail", kwargs={"id": self.admin.id})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TestUserDelete(APITestCase):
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

    def _auth_as(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_delete_as_admin(self):
        self._auth_as(self.admin)
        url = reverse("user-detail", kwargs={"id": self.student.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_as_student_forbidden(self):
        self._auth_as(self.student)
        url = reverse("user-detail", kwargs={"id": self.admin.id})
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TestUserCreate(APITestCase):
    url = reverse("user-list")

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        refresh = RefreshToken.for_user(self.admin)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_create_returns_405(self):
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "TestPass123!",
        }
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertIn("detail", response.data)
        self.assertFalse(User.objects.filter(username="newuser").exists())


class TestUserUpdate(APITestCase):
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
            role="student",
        )

    def _auth_as(self, user):
        refresh = RefreshToken.for_user(user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_update_as_admin_can_change_role_and_is_active(self):
        self._auth_as(self.admin)
        url = reverse("user-detail", kwargs={"id": self.student.id})
        data = {"role": "admin", "is_active": False}
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.student.refresh_from_db()
        self.assertEqual(self.student.role, "admin")
        self.assertFalse(self.student.is_active)

    def test_update_as_owner_only_own_fields(self):
        self._auth_as(self.student)
        url = reverse("user-detail", kwargs={"id": self.student.id})
        data = {"bio": "Моё описание", "role": "admin"}
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["bio"], "Моё описание")
        self.student.refresh_from_db()
        self.assertEqual(self.student.bio, "Моё описание")
        self.assertEqual(self.student.role, "student")

    def test_update_as_student_other_user_forbidden(self):
        self._auth_as(self.student)
        url = reverse("user-detail", kwargs={"id": self.admin.id})
        data = {"bio": "Хак"}
        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class TestUserRetrieve404(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        refresh = RefreshToken.for_user(self.admin)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_retrieve_nonexistent_returns_404(self):
        url = reverse("user-detail", kwargs={"id": 99999})
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class TestUserListFilter(APITestCase):
    url = reverse("user-list")

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="TestPass123!",
            role="admin",
        )
        User.objects.create_user(
            username="student1",
            email="student1@example.com",
            password="TestPass123!",
            role="student",
        )
        User.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="TestPass123!",
            role="student",
        )
        refresh = RefreshToken.for_user(self.admin)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )

    def test_list_filter_by_role(self):
        response = self.client.get(self.url, {"role": "student"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usernames = [u["username"] for u in response.data["results"]]
        self.assertIn("student1", usernames)
        self.assertIn("student2", usernames)
        self.assertNotIn("admin", usernames)

    def test_list_search_by_username(self):
        response = self.client.get(self.url, {"search": "student1"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        usernames = [u["username"] for u in response.data["results"]]
        self.assertIn("student1", usernames)
        self.assertNotIn("student2", usernames)
