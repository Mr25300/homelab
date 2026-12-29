import re
from dataclasses import dataclass

from container_client import get_containers, start_container, stop_container
from rate_limit import RateLimiter


NAME_LABEL = "terraria.name"
PORT_LABEL = "terraria.port"
STOP_TIMEOUT = 60

server_mod_debounce: set[str] = set()
rate_limiter = RateLimiter({
    "list": 5.0,
    "status": 5.0,
    "start": 10.0,
    "stop": 30.0
})


@dataclass
class Server:
    id: str
    name: str
    port: int
    running: bool


def _get_server_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")


def _get_servers() -> dict[str, Server]:
    servers = {}

    for info in get_containers([NAME_LABEL, PORT_LABEL]):
        labels = info.get("Labels", {})
        name = labels[NAME_LABEL]
        slug = _get_server_slug(name)
        if slug in servers:
            continue

        try:
            port = int(labels[PORT_LABEL])
        except ValueError:
            continue

        servers[slug] = Server(
            info["Id"],
            name,
            port,
            info.get("State") == "running"
        )

    return servers


def _get_server(slug: str) -> Server:
    servers = _get_servers()
    if slug not in servers:
        raise RuntimeError(f'Server with slug "{slug}" not found')

    return servers[slug]


def get_server_list() -> dict[str, Server]:
    rate_limiter.check("list", "global")
    rate_limiter.start("list", "global")

    return _get_servers()


def get_server_status(slug: str) -> bool:
    rate_limiter.check("status", slug)
    rate_limiter.start("status", slug)

    return _get_server(slug).running


def start_server(slug: str) -> None:
    if slug in server_mod_debounce:
        raise RuntimeError("Server already starting/stopping, please wait")

    try:
        server_mod_debounce.add(slug)
        rate_limiter.check("start", slug)

        server = _get_server(slug)
        if server.running:
            raise RuntimeError("Server already active")

        start_container(server.id)
        rate_limiter.start("stop", slug)
    finally:
        server_mod_debounce.remove(slug)


def stop_server(slug: str) -> None:
    if slug in server_mod_debounce:
        raise RuntimeError("Server already stopping")

    try:
        server_mod_debounce.add(slug)
        rate_limiter.check("stop", slug)

        server = _get_server(slug)
        if not server.running:
            raise RuntimeError("Server already inactive")

        stop_container(server.id, stop_timeout=STOP_TIMEOUT)
        rate_limiter.start("start", slug)
    finally:
        server_mod_debounce.remove(slug)
