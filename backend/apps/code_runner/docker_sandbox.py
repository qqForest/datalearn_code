import base64

from django.conf import settings


def _decode(b: bytes | None) -> str:
    if b is None:
        return ""
    return b.decode("utf-8", errors="replace").strip()


def run_code(code: str, language: str) -> dict:
    """
    Запускает пользовательский код в изолированном Docker-контейнере.
    Лимиты: время (CODE_RUNNER_TIMEOUT_SECONDS), память (CODE_RUNNER_MEMORY_MB).
    Возвращает dict: stdout, stderr, status, exit_code (опционально).
    """
    timeout = getattr(settings, "CODE_RUNNER_TIMEOUT_SECONDS", 10)
    memory_mb = getattr(settings, "CODE_RUNNER_MEMORY_MB", 128)
    mem_limit = f"{memory_mb}m"

    if language == "python":
        image = "python:3.12-slim"
        code_b64 = base64.b64encode(code.encode()).decode()
        command = [
            "python",
            "-c",
            "import base64, os; exec(base64.b64decode(os.environ.get('CODE','')).decode())",
        ]
        env = {"CODE": code_b64}
    elif language == "javascript":
        image = "node:20-slim"
        code_b64 = base64.b64encode(code.encode()).decode()
        command = [
            "node",
            "-e",
            "eval(require('buffer').Buffer.from(process.env.CODE,'base64').toString())",
        ]
        env = {"CODE": code_b64}
    else:
        return {
            "stdout": "",
            "stderr": f"Unsupported language: {language}",
            "status": "error",
            "exit_code": None,
        }

    try:
        import docker
        from docker.types import HostConfig
        from requests.exceptions import ReadTimeout as RequestsReadTimeout
    except ImportError as e:
        return {
            "stdout": "",
            "stderr": "Docker SDK not available" if "docker" in str(e) else str(e),
            "status": "error",
            "exit_code": None,
        }

    client = docker.from_env()
    container = None
    try:
        host_config = HostConfig(
            mem_limit=mem_limit,
            mem_swap_limit=mem_limit,
            network_mode="none",
        )
        container = client.containers.create(
            image=image,
            command=command,
            environment=env,
            host_config=host_config,
        )
        container.start()

        try:
            wait_result = container.wait(timeout=timeout)
        except RequestsReadTimeout:
            container.kill()
            return {
                "stdout": _decode(container.logs(stdout=True, stderr=False)),
                "stderr": _decode(container.logs(stdout=False, stderr=True)),
                "status": "timeout",
                "exit_code": None,
            }

        exit_code = wait_result.get("StatusCode", -1)
        logs = container.logs(stdout=True, stderr=True, demux=True)
        if isinstance(logs, tuple) and len(logs) >= 2:
            stdout = _decode(logs[0])
            stderr = _decode(logs[1])
        else:
            stdout = _decode(logs) if logs else ""
            stderr = ""

        if exit_code == 137:
            status = "memory_limit"
        elif exit_code != 0:
            status = "error"
        else:
            status = "ok"

        return {
            "stdout": stdout,
            "stderr": stderr,
            "status": status,
            "exit_code": exit_code,
        }

    except Exception as e:
        err_msg = str(e)
        if "Timeout" in err_msg or "timeout" in err_msg.lower():
            status = "timeout"
        else:
            status = "error"
        if container:
            try:
                container.kill()
            except Exception:
                pass
        return {
            "stdout": "",
            "stderr": err_msg,
            "status": status,
            "exit_code": None,
        }
    finally:
        if container:
            try:
                container.remove(force=True)
            except Exception:
                pass
