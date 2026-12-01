import pytest

from src.solution import TopicBus, matches


class Sink:
    def __init__(self, name="h"):
        self.name = name
        self.received = []

    def __call__(self, topic, payload):
        self.received.append((topic, payload))


def test_exact_patterns_and_matches_function():
    assert matches("a.b", "a.b") is True
    assert matches("a.b", "a.c") is False
    assert matches("a.b", "a.b.c") is False
    assert matches("a", "a") is True
    bus = TopicBus()
    h = Sink()
    bus.subscribe("a.b", h)
    assert bus.publish("a.b", "x") == 1
    assert bus.publish("a.b.c", "y") == 0
    assert h.received == [("a.b", "x")]


def test_invalid_patterns_raise_value_error():
    bus = TopicBus()
    for bad in ("#.orders", "orders.#.eu", "", "a..b", "a.", ".a"):
        with pytest.raises(ValueError):
            bus.subscribe(bad, lambda t, p: None)
        with pytest.raises(ValueError):
            matches(bad, "a.b")


def test_raising_handler_is_recorded_and_delivery_continues():
    bus = TopicBus()
    after = Sink()

    def boom(topic, payload):
        raise RuntimeError("boom " + topic)

    bad_id = bus.subscribe("a.*", boom)
    bus.subscribe("a.*", after)
    assert bus.errors == []
    assert bus.publish("a.b", 1) == 2
    assert after.received == [("a.b", 1)]
    assert len(bus.errors) == 1
    assert bus.errors[0][0] == bad_id
    assert isinstance(bus.errors[0][1], RuntimeError)
    assert str(bus.errors[0][1]) == "boom a.b"
    assert bus.publish("a.c", 2) == 2
    assert len(bus.errors) == 2


def test_invalid_topics_raise_value_error_before_delivery():
    bus = TopicBus()
    h = Sink()
    bus.subscribe("#", h)
    for bad in ("", "a..b", "a.", ".a"):
        with pytest.raises(ValueError):
            bus.publish(bad, 1)
        with pytest.raises(ValueError):
            matches("#", bad)
    assert h.received == []


def test_subscription_ids_increase_from_one():
    bus = TopicBus()
    ids = [bus.subscribe("a", lambda t, p: None) for _ in range(3)]
    assert ids == [1, 2, 3]
    bus.unsubscribe(2)
    assert bus.subscribe("b", lambda t, p: None) == 4
    assert TopicBus().subscribe("z", lambda t, p: None) == 1


def test_hash_alone_and_star_hash_combinations():
    assert matches("#", "a") is True
    assert matches("#", "a.b.c") is True
    assert matches("*.#", "a") is False
    assert matches("*.#", "a.b") is True
    assert matches("*.#", "a.b.c") is True
    assert matches("a.*.c", "a.b.c") is True
    assert matches("a.*.c", "a.b.d") is False
    assert matches("a.*.#", "a.b") is False
    assert matches("a.*.#", "a.b.c") is True
