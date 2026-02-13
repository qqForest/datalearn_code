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
