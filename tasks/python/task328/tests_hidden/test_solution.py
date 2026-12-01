import pytest

from src.solution import TopicBus, matches


class Sink:
    def __init__(self, name="h"):
        self.name = name
        self.received = []

    def __call__(self, topic, payload):
        self.received.append((topic, payload))


def test_worked_example():
    bus = TopicBus()
    h1, h2 = Sink("h1"), Sink("h2")
    bus.subscribe("orders.*", h1)
    bus.subscribe("orders.#", h2)
    assert bus.publish("orders.eu", 1) == 2
    assert bus.publish("orders.eu.fr", 2) == 1
    assert bus.publish("orders", 3) == 0
    assert h1.received == [("orders.eu", 1)]
    assert h2.received == [("orders.eu", 1), ("orders.eu.fr", 2)]


def test_hash_matches_one_or_more_words_not_zero():
    assert matches("orders.#", "orders") is False
    assert matches("orders.#", "orders.eu") is True
    assert matches("orders.#", "orders.eu.fr.paris") is True
    assert matches("orders.#", "sales.eu") is False


def test_handlers_run_in_subscription_order_with_arguments():
    bus = TopicBus()
    order = []
    bus.subscribe("t.*", lambda t, p: order.append(("second", t, p)))
    bus.subscribe("#", lambda t, p: order.append(("third", t, p)))
    bus.subscribe("t.x", lambda t, p: order.append(("fourth", t, p)))
    assert bus.publish("t.x", {"k": 1}) == 3
    assert order == [("second", "t.x", {"k": 1}), ("third", "t.x", {"k": 1}), ("fourth", "t.x", {"k": 1})]


def test_unsubscribe_returns_bool_and_stops_delivery():
    bus = TopicBus()
    h = Sink()
    sid = bus.subscribe("a", h)
    assert bus.publish("a", 1) == 1
    assert bus.unsubscribe(sid) is True
    assert bus.unsubscribe(sid) is False
    assert bus.unsubscribe(999) is False
    assert bus.publish("a", 2) == 0
    assert h.received == [("a", 1)]


def test_star_matches_exactly_one_word():
    assert matches("a.*", "a") is False
    assert matches("a.*", "a.b") is True
    assert matches("a.*", "a.b.c") is False
    assert matches("*.b", "a.b") is True
    assert matches("*.b", "b") is False
    assert matches("*", "anything") is True
    assert matches("*", "a.b") is False


def test_non_callable_handler_raises_type_error():
    bus = TopicBus()
    with pytest.raises(TypeError):
        bus.subscribe("a", None)
    with pytest.raises(TypeError):
        bus.subscribe("a", "handler")
    assert bus.publish("a", 1) == 0


def test_publish_with_no_subscribers_and_same_handler_twice():
    bus = TopicBus()
    assert bus.publish("a.b", 1) == 0
    assert bus.errors == []
    h = Sink()
    bus.subscribe("a.b", h)
    bus.subscribe("a.#", h)
    assert bus.publish("a.b", 5) == 2
    assert h.received == [("a.b", 5), ("a.b", 5)]
