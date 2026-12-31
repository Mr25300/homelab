import os
from pathlib import Path

from config import LOCK_DIR


def is_locked(container_id: str) -> bool:
    if LOCK_DIR is None:
        raise ValueError("Lock directory not specified")

    try:
        lock_file = Path(LOCK_DIR) / f"{container_id}.lock"
        return lock_file.exists() and lock_file.is_file()
    except Exception:
        raise RuntimeError("Failed to check backup lock")
