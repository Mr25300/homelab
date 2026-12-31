from pathlib import Path


LOCK_DIR = Path("/run/bm-locks")


def is_locked(container_id: str) -> bool:
    try:
        lock_file = LOCK_DIR / f"{container_id}.lock"
        return lock_file.exists() and lock_file.is_file()
    except Exception:
        raise RuntimeError("Failed to check backup lock")
