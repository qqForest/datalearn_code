import os

from rest_framework import serializers

from apps.uploads.models import UploadedFile

EXTENSION_TO_TYPE = {
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".gif": "image",
    ".webp": "image",
    ".mp4": "video",
    ".webm": "video",
    ".mov": "video",
    ".pdf": "document",
    ".doc": "document",
    ".docx": "document",
}

SIZE_LIMITS_MB = {
    "image": 5,
    "video": 100,
    "document": 20,
}


class UploadedFileSerializer(serializers.ModelSerializer):
    uploaded_by = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = UploadedFile
        fields = ["id", "file", "file_type", "uploaded_by", "created_at"]
        read_only_fields = ["id", "uploaded_by", "created_at"]
        extra_kwargs = {"file_type": {"required": False}}

    def validate(self, attrs):
        file = attrs.get("file")
        if file:
            ext = os.path.splitext(file.name)[1].lower()
            file_type = EXTENSION_TO_TYPE.get(ext)
            if not file_type:
                raise serializers.ValidationError(
                    {"file": "Недопустимый тип файла. Разрешены: изображения, видео, документы."}
                )
            limit_bytes = SIZE_LIMITS_MB[file_type] * 1024 * 1024
            if file.size > limit_bytes:
                raise serializers.ValidationError(
                    {"file": f"Размер файла превышает допустимый ({SIZE_LIMITS_MB[file_type]} МБ)."}
                )
            attrs["file_type"] = file_type
        return attrs
