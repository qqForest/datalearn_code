from rest_framework import serializers

from apps.progress.models import UserProgress


class SubmitLessonSerializer(serializers.Serializer):
    code = serializers.CharField(allow_blank=False)
    code_task_id = serializers.IntegerField(required=False, allow_null=True)


class LessonShortSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField(read_only=True)
    order = serializers.IntegerField(read_only=True)


class CourseShortSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    title = serializers.CharField(read_only=True)
    slug = serializers.SlugField(read_only=True)


class UserProgressListSerializer(serializers.ModelSerializer):
    lesson = LessonShortSerializer(read_only=True)
    course = CourseShortSerializer(source="lesson.course", read_only=True)

    class Meta:
        model = UserProgress
        fields = ["id", "lesson", "course", "status", "completed_at"]
        read_only_fields = ["id", "lesson", "course", "status", "completed_at"]
