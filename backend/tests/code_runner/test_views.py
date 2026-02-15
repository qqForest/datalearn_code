from unittest.mock import MagicMock, patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User


def _auth_as(client, user):
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")


class TestRunCodeView(APITestCase):
    url = reverse("run-code")

    def setUp(self):
        self.user = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )

    def _auth_as(self, user):
        _auth_as(self.client, user)

    @patch("apps.code_runner.views.run_user_code")
    def test_post_success(self, mock_run_user_code):
        mock_result = MagicMock()
        mock_result.get.return_value = {
            "stdout": "hello",
            "stderr": "",
            "status": "ok",
        }
        mock_run_user_code.apply_async.return_value = mock_result

        self._auth_as(self.user)
        response = self.client.post(
            self.url,
            {"code": "print('hello')", "language": "python"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["stdout"], "hello")
        self.assertEqual(response.data["stderr"], "")
        self.assertEqual(response.data["status"], "ok")
        mock_run_user_code.apply_async.assert_called_once_with(
            args=["print('hello')", "python"]
        )

    def test_post_unauthenticated(self):
        response = self.client.post(
            self.url,
            {"code": "print(1)", "language": "python"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_post_empty_code(self):
        self._auth_as(self.user)
        response = self.client.post(
            self.url,
            {"code": "", "language": "python"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("code", response.data)

    def test_post_invalid_language(self):
        self._auth_as(self.user)
        response = self.client.post(
            self.url,
            {"code": "print(1)", "language": "sql"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("language", response.data)

    def test_post_missing_fields(self):
        self._auth_as(self.user)
        response = self.client.post(
            self.url,
            {},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
