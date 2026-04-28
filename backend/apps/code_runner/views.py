from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.code_runner.serializers import RunCodeResponseSerializer, RunCodeSerializer
from apps.code_runner.tasks import run_user_code


class RunCodeView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = RunCodeSerializer

    @extend_schema(
        request=RunCodeSerializer,
        responses={
            200: RunCodeResponseSerializer,
            400: None,
            503: None,
            504: None,
        },
    )
    def post(self, request):
        serializer = RunCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        code = serializer.validated_data["code"]
        language = serializer.validated_data["language"]

        timeout = getattr(settings, "CODE_RUNNER_TIMEOUT_SECONDS", 10) + 2

        try:
            result = run_user_code.apply_async(args=[code, language])
            data = result.get(timeout=timeout)
        except Exception as e:
            err = str(e).lower()
            if "timeout" in err or "timed out" in err:
                return Response(
                    {"detail": "Превышено время ожидания выполнения кода."},
                    status=status.HTTP_504_GATEWAY_TIMEOUT,
                )
            return Response(
                {"detail": "Сервис выполнения кода временно недоступен."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {
                "stdout": data.get("stdout", ""),
                "stderr": data.get("stderr", ""),
                "status": data.get("status", "error"),
            },
            status=status.HTTP_200_OK,
        )
