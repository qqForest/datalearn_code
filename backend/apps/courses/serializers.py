from rest_framework import serializers

from apps.users.serializers import UserShortSerializer
from apps.courses.models import Course, Tag


class TagShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]
        read_only_fields = ["id"]


class CourseListSerializer(serializers.ModelSerializer):
    author = UserShortSerializer(read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "level",
            "language",
            "cover_image",
            "author",
            "created_at",
        ]
        read_only_fields = ["id", "author", "created_at"]


class CourseDetailSerializer(serializers.ModelSerializer):
    author = UserShortSerializer(read_only=True)
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, required=False
    )

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "cover_image",
            "author",
            "level",
            "language",
            "tags",
            "is_published",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "author", "created_at", "updated_at"]

    def validate_title(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Минимум 3 символа.")
        return value
