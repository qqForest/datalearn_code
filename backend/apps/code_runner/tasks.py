from celery import shared_task

from apps.code_runner.docker_sandbox import run_code


@shared_task(
    bind=True,
    max_retries=2,
    default_retry_delay=5,
    soft_time_limit=12,
    time_limit=15,
)
def run_user_code(self, code: str, language: str) -> dict:
    """
    Запускает пользовательский код в Docker-песочнице.
    Аргументы — только примитивы (code, language).
    """
    return run_code(code, language)
