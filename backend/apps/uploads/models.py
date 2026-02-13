from django.conf import settings
from django.db import models


class UploadedFile(models.Model):
    FILE_TYPE_CHOICES = [
        ("image", "Изображение"),
        ("video", "Видео"),
        ("document", "Документ"),
    ]

    file = models.FileField(upload_to="uploads/%Y/%m/")
    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploads",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.file.name} ({self.file_type})"
