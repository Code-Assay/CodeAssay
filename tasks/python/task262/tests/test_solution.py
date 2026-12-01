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
