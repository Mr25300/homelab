from collections import defaultdict
import time


class CooldownHandler:
    _cooldowns: dict[str, float]
    _cache: dict[str, dict[str, float]]

    def __init__(self, cooldowns: dict[str, float]):
        self._cooldowns = cooldowns
        self._cache = defaultdict(dict)

    def cleanup(self, bucket: str, slug: str) -> None:
        bucket_cache = self._cache.get(bucket, {})
        bucket_cache.pop(slug, None)

        if not bucket_cache:
            self._cache.pop(bucket, None)

    def get_cooldown(self, bucket: str) -> float:
        return self._cooldowns.get(bucket, 0.0)

    def check(self, bucket: str, slug: str) -> None:
        last_time = self._cache.get(bucket, {}).get(slug)
        if last_time is None:
            return

        time_left = self.get_cooldown(bucket) - time.monotonic() + last_time
        if time_left > 0:
            raise ValueError(f"Cooldown active ({time_left:.2f}s left)")

        self.cleanup(bucket, slug)

    def start(self, bucket: str, slug: str) -> None:
        self._cache[bucket][slug] = time.monotonic()
