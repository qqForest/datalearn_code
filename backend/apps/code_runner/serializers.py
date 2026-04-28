from django.conf import settings
from rest_framework import serializers


class RunCodeSerializer(serializers.Serializer):
    LANGUAGE_CHOICES = [("python", "Python"), ("javascript", "JavaScript"), ("sql", "SQL")]

    code = serializers.CharField(allow_blank=False, trim_whitespace=False)
    language = serializers.ChoiceField(choices=LANGUAGE_CHOICES)

    def validate_code(self, value):
        max_len = getattr(settings, "CODE_RUNNER_MAX_CODE_LENGTH", 100 * 1024)
        if len(value.encode("utf-8")) > max_len:
            raise serializers.ValidationError(
                f"Код не должен превышать {max_len} байт."
            )
        return value


class RunCodeResponseSerializer(serializers.Serializer):
    stdout = serializers.CharField(allow_blank=True)
    stderr = serializers.CharField(allow_blank=True)
    status = serializers.CharField()
