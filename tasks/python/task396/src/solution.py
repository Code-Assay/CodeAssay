import asyncio
import math


class BatchWriter:
    def __init__(self, flush, batch_size: int, flush_interval: float, clock):
        if not callable(flush):
            raise TypeError("flush must be callable")
        if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
            raise ValueError("batch_size must be an int >= 1")
        if (isinstance(flush_interval, bool) or not isinstance(flush_interval, (int, float))
                or not math.isfinite(flush_interval) or flush_interval <= 0):
            raise ValueError("flush_interval must be a positive number")
        self._flush = flush
        self._batch_size = batch_size
        self._interval = flush_interval
        self._clock = clock
        self._batch = []
        self._first_at = None
        self._lock = asyncio.Lock()
        self._closed = False
        self._flushed = 0

    @property
    def pending(self) -> int:
        return len(self._batch)

    @property
    def flushed(self) -> int:
        return self._flushed

    def _due(self) -> bool:
        return bool(self._batch) and self._clock() - self._first_at >= self._interval

    async def _do_flush(self) -> bool:
        if not self._batch:
            return False
        items = self._batch
        self._batch = []
        self._first_at = None
        async with self._lock:
            await self._flush(items)
            self._flushed += 1
        return True

    async def add(self, item) -> None:
        if self._closed:
            raise RuntimeError("writer is closed")
        if not self._batch:
            self._first_at = self._clock()
        self._batch.append(item)
        if len(self._batch) >= self._batch_size or self._due():
            await self._do_flush()

    async def flush_if_due(self) -> bool:
        if self._due():
            return await self._do_flush()
        return False

    async def flush_now(self) -> bool:
        return await self._do_flush()

    async def close(self) -> None:
        self._closed = True
        await self._do_flush()
