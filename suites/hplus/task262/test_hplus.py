import asyncio

import pytest

from src.solution import Channel, ChannelClosed


async def settle(rounds=10):
    """Give other tasks a chance to run without waiting on the wall clock."""
    for _ in range(rounds):
        await asyncio.sleep(0)


def test_rule02_capacity_that_is_not_an_int_raises_type_error():
    """Rule 2: the constructor raises TypeError if capacity is not an int"""
    for bad in (3.5, "4", None, [2]):
        with pytest.raises(TypeError):
            Channel(bad)


def test_rule03_bool_capacity_raises_type_error():
    """Rule 3: (bool is not accepted)"""
    with pytest.raises(TypeError):
        Channel(True)


def test_rule04_capacity_below_one_raises_value_error():
    """Rule 4: and ValueError if capacity < 1"""
    for bad in (0, -1, -100):
        with pytest.raises(ValueError):
            Channel(bad)


def test_rule05_send_returns_none():
    """Rule 5: async send(item: Any) -> None"""

    async def main():
        ch = Channel(2)
        assert await ch.send("a") is None
        assert await ch.send(0) is None

    asyncio.run(main())


def test_rule15_close_returns_none():
    """Rule 15: close() -> None"""

    async def main():
        ch = Channel(1)
        assert ch.close() is None

    asyncio.run(main())


def test_rule19_close_wakes_every_waiting_receiver_and_sender():
    """Rule 19: and wakes every waiting sender and receiver"""

    async def main():
        empty = Channel(1)
        receivers = [asyncio.create_task(empty.receive()) for _ in range(3)]
        await settle()
        empty.close()
        results = await asyncio.wait_for(asyncio.gather(*receivers, return_exceptions=True), 15)
        assert all(isinstance(result, ChannelClosed) for result in results)

        full = Channel(1)
        await full.send("kept")
        senders = [asyncio.create_task(full.send(number)) for number in range(3)]
        await settle()
        full.close()
        results = await asyncio.wait_for(asyncio.gather(*senders, return_exceptions=True), 15)
        assert all(isinstance(result, ChannelClosed) for result in results)

    asyncio.run(main())


def test_rule23_properties_cannot_be_changed_by_assignment():
    """Rule 23: The read-only properties are"""
    ch = Channel(3)
    before = (ch.capacity, ch.size, ch.closed)
    for name, value in (("capacity", 9), ("size", 2), ("closed", True)):
        try:
            setattr(ch, name, value)
        except Exception:
            pass
    assert (ch.capacity, ch.size, ch.closed) == before


def test_rule25_capacity_property_returns_the_capacity():
    """Rule 25: The read-only properties are [...] capacity"""
    assert Channel(5).capacity == 5
    assert Channel(12).capacity == 12

    async def main():
        ch = Channel(2)
        await ch.send("x")
        assert ch.capacity == 2

    asyncio.run(main())
