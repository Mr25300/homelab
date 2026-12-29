import os
import json
from http.client import HTTPConnection
import socket
import urllib.parse


DOCKER_SOCK = os.environ.get("DOCKER_SOCK", "/var/run/docker.sock")


class UnixHTTPConnection(HTTPConnection):
    def __init__(self, path: str, timeout: float = 10.0):
        super().__init__("localhost", timeout=timeout)
        self.sock_path = path

    def connect(self) -> None:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.connect(self.sock_path)
        self.sock = sock


class DockerError(Exception):
    def __init__(self, message: str, status: int | None = None, error: str | None = None, user_message: str | None = None):
        super().__init__(message)
        self.user_message = user_message or message


def docker_request(method: str, path: str) -> tuple[int, str]:
    conn = UnixHTTPConnection(DOCKER_SOCK)
    try:
        conn.request(method, path)
        resp = conn.getresponse()
        body = resp.read().decode("utf-8", errors="replace")
        return resp.status, body
    finally:
        conn.close()


def get_containers(filter_labels: list[str] | None = None) -> list[dict]:
    json_filters = {}
    if filter_labels is not None:
        json_filters = {"label": filter_labels}

    filters = urllib.parse.quote(json.dumps(json_filters))
    status, body = docker_request("GET", f"/containers/json?all=1&filters={filters}")
    if status != 200:
        raise RuntimeError("Failed to list containers")

    return [item for item in json.loads(body)]


def start_container(container_id: str) -> None:
    status, body = docker_request("POST", f"/containers/{container_id}/start")
    if status not in (204, 304):
        raise RuntimeError(f"Failed to start container")


def stop_container(container_id: str, stop_timeout: int = 10) -> None:
    status, body = docker_request("POST", f"/containers/{container_id}/stop?t={stop_timeout}")
    if status not in (204, 304, 404):
        raise RuntimeError(f"Failed to stop container")
