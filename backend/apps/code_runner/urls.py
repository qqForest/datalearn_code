from django.urls import path

from apps.code_runner.views import RunCodeView

urlpatterns = [
    path("run-code/", RunCodeView.as_view(), name="run-code"),
]
