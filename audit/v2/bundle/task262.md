# task262: Async Bounded Channel

## Description

In src/solution.py implement class ChannelClosed(RuntimeError) and class Channel using only the Python standard library. Channel(capacity: int) is an asyncio channel; the constructor raises TypeError if capacity is not an int (bool is not accepted) and ValueError if capacity < 1. async send(item: Any) -> None appends item; while the channel already holds capacity items it waits until a receiver takes one; it raises ChannelClosed when the channel is closed, both when called after close() and when close() happens while it is waiting, and an item is never appended to a closed channel. async receive() -> Any removes and returns the oldest item; while the channel is empty it waits until an item arrives; it raises ChannelClosed when the channel is closed and empty, both when called in that state and when close() happens while it is waiting. Items are received in the exact order they were sent. close() -> None is a plain function, is idempotent, marks the channel closed and wakes every waiting sender and receiver; items already in the channel stay and can still be received. The channel supports async iteration: async for item in channel yields the items in order and ends without an error once the channel is closed and empty. The read-only properties are size (number of items currently held), capacity, and closed (bool). Waiting never uses time.sleep or asyncio.sleep; a waiter suspends on a future that send, receive or close resolves. Tests observe that a producer sending 20 items into a channel of capacity 3 never sees size above 3 and stays suspended while the channel is full, and that a receiver waiting on an empty channel is released by close() with ChannelClosed. Example: ch = Channel(2); await ch.send('a'); await ch.send('b'); ch.size is 2; await ch.receive() returns 'a'; ch.close(); ch.closed is True; await ch.receive() returns 'b'; await ch.receive() raises ChannelClosed; await ch.send('c') raises ChannelClosed; a second ch.close() does nothing.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import asyncio

import pytest

from src.solution import Channel, ChannelClosed


async def settle(rounds=10):
    """Give other tasks a chance to run without waiting on the wall clock."""
    for _ in range(rounds):
        await asyncio.sleep(0)


def test_example_from_description():
    async def main():
        ch = Channel(2)
        await ch.send("a")
        await ch.send("b")
        assert ch.size == 2
        assert await ch.receive() == "a"
        ch.close()
        assert ch.closed is True
        assert await ch.receive() == "b"
        with pytest.raises(ChannelClosed):
            await ch.receive()
        with pytest.raises(ChannelClosed):
            await ch.send("c")
        ch.close()
        assert ch.closed is True
        assert ch.size == 0

    asyncio.run(main())


def test_producer_of_twenty_items_never_exceeds_capacity_three():
    async def main():
        ch = Channel(3)
        sizes = []

        async def producer():
            for i in range(20):
                await ch.send(i)
                sizes.append(ch.size)
            ch.close()

        task = asyncio.create_task(producer())
        await settle(30)
        assert ch.size == 3
        assert not task.done()
        received = [await ch.receive() for _ in range(20)]
        await task
        assert received == list(range(20))
        assert max(sizes) == 3
        assert ch.size == 0

    asyncio.run(main())


def test_waiting_receiver_is_released_by_close_with_channel_closed():
    async def main():
        ch = Channel(1)
        task = asyncio.create_task(ch.receive())
        await settle()
        assert not task.done()
        ch.close()
        await settle()
        assert task.done()
        with pytest.raises(ChannelClosed):
            task.result()
        assert issubclass(ChannelClosed, RuntimeError)
        with pytest.raises(RuntimeError):
            await ch.receive()

    asyncio.run(main())


def test_capacity_below_one_or_bool_raises():
    with pytest.raises(ValueError):
        Channel(0)
    with pytest.raises(ValueError):
        Channel(-2)
    with pytest.raises(TypeError):
        Channel(True)
    with pytest.raises(TypeError):
        Channel(2.0)
    ch = Channel(1)
    assert ch.capacity == 1
    assert ch.size == 0
    assert ch.closed is False


def test_async_for_yields_items_in_order_until_closed_and_drained():
    async def main():
        ch = Channel(2)

        async def producer():
            for word in ["x", "y", "z", "w", "v"]:
                await ch.send(word)
            ch.close()

        task = asyncio.create_task(producer())
        got = []
        async for item in ch:
            got.append(item)
        await task
        assert got == ["x", "y", "z", "w", "v"]
        assert ch.size == 0
        assert ch.closed is True

    asyncio.run(main())


def test_capacity_one_send_blocks_exactly_at_capacity():
    async def main():
        ch = Channel(1)
        await ch.send("first")
        assert ch.size == 1
        second = asyncio.create_task(ch.send("second"))
        await settle()
        assert not second.done()
        assert ch.size == 1
        assert await ch.receive() == "first"
        await settle()
        assert second.done()
        assert second.result() is None
        assert ch.size == 1
        assert await ch.receive() == "second"
        assert ch.size == 0

    asyncio.run(main())


def test_waiting_sender_is_released_by_close_and_item_is_not_appended():
    async def main():
        ch = Channel(1)
        await ch.send("kept")
        blocked = asyncio.create_task(ch.send("dropped"))
        await settle()
        assert not blocked.done()
        ch.close()
        await settle()
        assert blocked.done()
        with pytest.raises(ChannelClosed):
            blocked.result()
        assert ch.size == 1
        assert await ch.receive() == "kept"
        with pytest.raises(ChannelClosed):
            await ch.receive()

    asyncio.run(main())


def test_close_is_idempotent_and_send_after_close_raises_even_when_empty():
    async def main():
        ch = Channel(4)
        assert ch.closed is False
        ch.close()
        ch.close()
        assert ch.closed is True
        assert ch.capacity == 4
        with pytest.raises(ChannelClosed):
            await ch.send(1)
        assert ch.size == 0
        with pytest.raises(ChannelClosed):
            await ch.receive()

    asyncio.run(main())


def test_multiple_consumers_receive_each_item_exactly_once():
    async def main():
        ch = Channel(2)
        got = {0: [], 1: [], 2: []}

        async def consumer(k):
            async for item in ch:
                got[k].append(item)

        consumers = [asyncio.create_task(consumer(k)) for k in range(3)]
        for i in range(30):
            await ch.send(i)
        ch.close()
        await asyncio.gather(*consumers)
        merged = sorted(got[0] + got[1] + got[2])
        assert merged == list(range(30))
        assert all(items == sorted(items) for items in got.values())

    asyncio.run(main())


def test_items_sent_before_close_are_still_received_in_order():
    async def main():
        ch = Channel(3)
        await ch.send(1)
        await ch.send(2)
        await ch.send(3)
        ch.close()
        with pytest.raises(ChannelClosed):
            await ch.send(4)
        assert ch.size == 3
        assert [await ch.receive() for _ in range(3)] == [1, 2, 3]
        with pytest.raises(ChannelClosed):
            await ch.receive()

    asyncio.run(main())


def test_async_for_over_closed_empty_channel_yields_nothing():
    async def main():
        ch = Channel(1)
        ch.close()
        got = [item async for item in ch]
        assert got == []
        assert ch.size == 0
        single = Channel(1)
        await single.send("only")
        single.close()
        assert [item async for item in single] == ["only"]

    asyncio.run(main())
```
