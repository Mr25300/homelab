import os


def _require_env(name: str) -> str:
    val = os.environ.get(name)
    if val is None:
        raise ValueError(f"{name} is required")
    return val


BOT_TOKEN = _require_env("BOT_TOKEN")
GUILD_ID = _require_env("GUILD_ID")
LOCK_DIR = _require_env("LOCK_DIR")
DOCKER_SOCK = os.environ.get("DOCKER_SOCK", "/var/run/docker.sock")
