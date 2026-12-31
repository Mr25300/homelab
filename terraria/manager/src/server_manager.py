import re
from dataclasses import dataclass

from container_client import get_containers, start_container, stop_container
from lock_handler import is_locked
from cooldowns import CooldownHandler


NAME_LABEL = "terraria.name"
PORT_LABEL = "terraria.port"
ACTIVE_SERVER_LIMIT = 1
STOP_TIMEOUT = 60

server_mod_debounce: set[str] = set()
cooldowns = CooldownHandler({
    "list": 5.0,
    "status": 5.0,
    "start_after_stop": 15.0,
    "stop_after_start": 45.0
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


def _get_server(slug: str, servers: dict[str, Server] | None = None) -> Server:
    if servers is None:
        servers = _get_servers()

    if slug not in servers:
        raise RuntimeError(f'Server with slug "{slug}" not found')

    return servers[slug]


def _get_active_server_count(slug: str, servers: dict[str, Server] | None = None) -> int:
    if servers is None:
        servers = _get_servers()

    return len([slug for slug in servers if servers[slug].running])


def get_server_list() -> dict[str, Server]:
    cooldowns.check("list", "global")
    cooldowns.start("list", "global")

    return _get_servers()


def get_server_status(slug: str) -> bool:
    cooldowns.check("status", slug)
    cooldowns.start("status", slug)

    return _get_server(slug).running


def start_server(slug: str) -> None:
    if slug in server_mod_debounce:
        raise RuntimeError("Server already starting/stopping")

    try:
        server_mod_debounce.add(slug)
        cooldowns.check("start_after_stop", slug)

        servers = _get_servers()
        server = _get_server(slug)
        if server.running:
            raise RuntimeError("Server already active")
        if is_locked(server.id):
            raise RuntimeError("Server undergoing backups")

        active_count = _get_active_server_count(slug, servers)
        if active_count >= ACTIVE_SERVER_LIMIT:
            raise RuntimeError(f"Active server limit of {active_count} has been reached")

        start_container(server.id)
        cooldowns.start("stop_after_start", slug)
    finally:
        server_mod_debounce.discard(slug)


def stop_server(slug: str) -> None:
    if slug in server_mod_debounce:
        raise RuntimeError("Server already starting/stopping")

    try:
        server_mod_debounce.add(slug)
        cooldowns.check("stop_after_start", slug)

        server = _get_server(slug)
        if not server.running:
            raise RuntimeError("Server already inactive")

        stop_container(server.id, STOP_TIMEOUT)
        cooldowns.start("start_after_stop", slug)
    finally:
        server_mod_debounce.discard(slug)
