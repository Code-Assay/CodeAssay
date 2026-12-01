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
