import asyncio
import collections


class ChannelClosed(RuntimeError):
    """Raised by send on a closed channel and by receive on a closed, drained channel."""


class Channel:
    def __init__(self, capacity):
        if isinstance(capacity, bool) or not isinstance(capacity, int):
            raise TypeError("capacity must be an int")
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self._capacity = capacity
        self._items = collections.deque()
        self._senders, self._receivers = collections.deque(), collections.deque()
        self._closed = False

    @property
    def size(self):
        return len(self._items)

    @property
    def capacity(self):
        return self._capacity

    @property
    def closed(self):
        return self._closed

    async def _wait(self, waiters):
        future = asyncio.get_running_loop().create_future()
        waiters.append(future)
        try:
            await future
        finally:
            if future in waiters:
                waiters.remove(future)

    @staticmethod
    def _wake(waiters):
        while waiters:
            future = waiters.popleft()
            future.done() or future.set_result(None)

    async def send(self, item):
        while True:
            if self._closed:
                raise ChannelClosed("channel is closed")
            if len(self._items) < self._capacity:
                self._items.append(item)
                self._wake(self._receivers)
                return
            await self._wait(self._senders)

    async def receive(self):
        while True:
            if self._items:
                item = self._items.popleft()
                self._wake(self._senders)
                return item
            if self._closed:
                raise ChannelClosed("channel is closed and drained")
            await self._wait(self._receivers)

    def close(self):
        self._closed = True
        self._wake(self._senders)
        self._wake(self._receivers)

    def __aiter__(self):
        return self

    async def __anext__(self):
        try:
            return await self.receive()
        except ChannelClosed:
            raise StopAsyncIteration
