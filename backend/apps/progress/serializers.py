from rest_framework import serializers

from apps.progress.models import Achievement, UserProgress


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


class AchievementListSerializer(serializers.ModelSerializer):
    earned = serializers.SerializerMethodField()
    earned_at = serializers.SerializerMethodField()

    class Meta:
        model = Achievement
        fields = ["id", "title", "description", "icon", "earned", "earned_at"]
        read_only_fields = ["id", "title", "description", "icon", "earned", "earned_at"]

    def get_earned(self, obj):
        user_achievements = list(obj.users.all())
        return len(user_achievements) > 0

    def get_earned_at(self, obj):
        user_achievements = list(obj.users.all())
        if user_achievements:
            return user_achievements[0].earned_at
        return None


class UserProgressListSerializer(serializers.ModelSerializer):
    lesson = LessonShortSerializer(read_only=True)
    course = CourseShortSerializer(source="lesson.course", read_only=True)

    class Meta:
        model = UserProgress
        fields = ["id", "lesson", "course", "status", "completed_at"]
        read_only_fields = ["id", "lesson", "course", "status", "completed_at"]
