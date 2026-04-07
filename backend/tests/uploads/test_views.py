from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.uploads.models import UploadedFile
from apps.users.models import User


class TestFileUploadView(APITestCase):
    url = reverse("file-upload")

    def setUp(self):
        self.user = User.objects.create_user(
            username="uploader",
            email="uploader@example.com",
            password="TestPass123!",
        )
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

    def test_upload_image_success(self):
        image = SimpleUploadedFile("photo.jpg", b"fake-image-content", content_type="image/jpeg")
        response = self.client.post(self.url, {"file": image}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["file_type"], "image")
        self.assertEqual(response.data["uploaded_by"], self.user.id)
        self.assertTrue(UploadedFile.objects.filter(uploaded_by=self.user).exists())

    def test_upload_video_success(self):
        video = SimpleUploadedFile("clip.mp4", b"fake-video-content", content_type="video/mp4")
        response = self.client.post(self.url, {"file": video}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["file_type"], "video")

    def test_upload_document_success(self):
        doc = SimpleUploadedFile("report.pdf", b"fake-pdf-content", content_type="application/pdf")
        response = self.client.post(self.url, {"file": doc}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["file_type"], "document")

    def test_upload_invalid_extension_400(self):
        exe = SimpleUploadedFile("virus.exe", b"MZ", content_type="application/octet-stream")
        response = self.client.post(self.url, {"file": exe}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("file", response.data)

    def test_upload_image_too_large_400(self):
        # 5 МБ + 1 байт
        large_content = b"x" * (5 * 1024 * 1024 + 1)
        large_image = SimpleUploadedFile("big.png", large_content, content_type="image/png")
        response = self.client.post(self.url, {"file": large_image}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("file", response.data)

    def test_upload_unauthenticated_401(self):
        self.client.credentials()
        image = SimpleUploadedFile("photo.jpg", b"content", content_type="image/jpeg")
        response = self.client.post(self.url, {"file": image}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_upload_no_file_400(self):
        response = self.client.post(self.url, {}, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
