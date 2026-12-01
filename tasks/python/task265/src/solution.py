"""Asyncio resource pool with lazy creation, timeouts and leases."""

import asyncio
import contextlib


class AsyncPool:
    def __init__(self, factory, max_size):
        if isinstance(max_size, bool) or not isinstance(max_size, int):
            raise TypeError("max_size must be an int")
        if max_size < 1:
            raise ValueError("max_size must be >= 1")
        self._factory = factory
        self._max_size = max_size
        self._idle = []
        self._in_use = []
        self._closed = False
        self._waiting = 0
        self._permits = asyncio.Semaphore(max_size)

    @property
    def size(self):
        return len(self._idle) + len(self._in_use)

    @property
    def idle(self):
        return len(self._idle)

    @property
    def in_use(self):
        return len(self._in_use)

    async def acquire(self, timeout=None):
        if self._closed:
            raise RuntimeError("pool is closed")
        if timeout is not None and timeout < 0:
            raise ValueError("timeout must be >= 0")
        self._waiting += 1
        try:
            if timeout is None or not self._permits.locked():
                await self._permits.acquire()
            else:
                try:
                    await asyncio.wait_for(self._permits.acquire(), timeout)
                except asyncio.TimeoutError:
                    raise TimeoutError("no resource available within %s seconds" % timeout)
        finally:
            self._waiting -= 1
        if self._closed:
            self._permits.release()
            raise RuntimeError("pool is closed")
        try:
            resource = self._idle.pop() if self._idle else await self._factory()
        except BaseException:
            self._permits.release()
            raise
        if self._closed:
            close = getattr(resource, "close", None)
            if close is not None:
                await close()
            self._permits.release()
            raise RuntimeError("pool is closed")
        self._in_use.append(resource)
        return resource

    def release(self, resource):
        for index, held in enumerate(self._in_use):
            if held is resource:
                del self._in_use[index]
                self._idle.append(resource)
                self._permits.release()
                return
        raise ValueError("resource is not in use")

    @contextlib.asynccontextmanager
    async def lease(self, timeout=None):
        resource = await self.acquire(timeout)
        try:
            yield resource
        finally:
            self.release(resource)

    async def close(self):
        self._closed = True
        for _ in range(self._waiting):
            self._permits.release()
        for resource in self._idle + self._in_use:
            close = getattr(resource, "close", None)
            if close is not None:
                await close()
        self._idle.clear()
        self._in_use.clear()
