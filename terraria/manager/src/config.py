import os


def _get_env(name: str) -> str:
    val = os.environ.get(name)
    if val is None:
        raise ValueError(f"{name} is required")
    return val


BOT_TOKEN = _get_env("BOT_TOKEN")
GUILD_ID = _get_env("GUILD_ID")
LOCK_DIR = _get_env("LOCK_DIR")
