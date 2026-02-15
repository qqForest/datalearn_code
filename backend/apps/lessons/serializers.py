from rest_framework import serializers

from apps.lessons.models import CodeTask, Hint, Lesson


class CodeTaskShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodeTask
        fields = ["id", "description", "starter_code", "expected_output", "language"]
        read_only_fields = ["id"]


class HintShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hint
        fields = ["id", "order", "text"]
        read_only_fields = ["id"]


class LessonListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "title", "order", "created_at"]
        read_only_fields = ["id", "created_at"]


class LessonDetailSerializer(serializers.ModelSerializer):
    code_tasks = CodeTaskShortSerializer(many=True, read_only=True)
    hints = HintShortSerializer(many=True, read_only=True)

    class Meta:
        model = Lesson
        fields = [
            "id",
            "course",
            "title",
            "order",
            "content_markdown",
            "is_published",
            "created_at",
            "updated_at",
            "code_tasks",
            "hints",
        ]
        read_only_fields = ["id", "course", "created_at", "updated_at"]
