import asyncio
import math


class AsyncCache:
    def __init__(self, loader, ttl, clock):
        if not callable(loader):
            raise TypeError("loader must be callable")
        if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
            raise ValueError("ttl must be a positive number")
        self._loader = loader
        self._ttl = ttl
        self._clock = clock
        self._entries = {}   # key -> (value, stored_at)
        self._inflight = {}  # key -> Future
        self._hits = 0
        self._misses = 0
        self._loads = 0

    async def get(self, key):
        entry = self._entries.get(key)
        if entry is not None and self._clock() - entry[1] < self._ttl:
            self._hits += 1
            return entry[0]
        self._misses += 1
        future = self._inflight.get(key)
        if future is None:
            future = asyncio.get_running_loop().create_future()
            self._inflight[key] = future
            self._loads += 1
            try:
                value = await self._loader(key)
            except BaseException as exc:
                self._inflight.pop(key, None)
                future.set_exception(exc)
                future.exception()  # mark it retrieved even when no follower awaits it
                raise
            self._entries[key] = (value, self._clock())
            self._inflight.pop(key, None)
            future.set_result(value)
            return value
        return await asyncio.shield(future)

    def invalidate(self, key) -> bool:
        return self._entries.pop(key, None) is not None

    def clear(self) -> None:
        self._entries.clear()

    @property
    def stats(self) -> dict:
        return {"hits": self._hits, "misses": self._misses, "loads": self._loads}

    @property
    def size(self) -> int:
        return len(self._entries)
