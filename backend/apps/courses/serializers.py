from rest_framework import serializers

from apps.users.serializers import UserShortSerializer
from apps.courses.models import Course, Tag


class TagShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name", "slug"]
        read_only_fields = ["id", "name", "slug"]


class CourseListSerializer(serializers.ModelSerializer):
    tags = TagShortSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "level",
            "language",
            "cover_image",
            "tags",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CourseDetailSerializer(serializers.ModelSerializer):
    author = UserShortSerializer(read_only=True)
    tags = TagShortSerializer(many=True, read_only=True)
    lessons_count = serializers.IntegerField(read_only=True)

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
            "lessons_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "author",
            "lessons_count",
            "created_at",
            "updated_at",
        ]


class CourseCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "cover_image",
            "level",
            "language",
            "tags",
            "is_published",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Минимум 3 символа.")
        return value

    def validate_slug(self, value):
        qs = Course.objects.filter(slug=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Курс с таким slug уже существует.")
        return value
