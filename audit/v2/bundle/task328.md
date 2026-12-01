# task328: Topic Pattern Publish Subscribe

## Description

Implement a publish subscribe bus with topic patterns. A topic is a str of one or more words separated by single dots; an empty topic or an empty word (for example 'a..b' or 'a.') raises ValueError. A pattern has the same shape, and in a pattern the word '*' matches exactly one topic word and the word '#' matches one or more topic words; '#' may appear only as the last word of the pattern, else ValueError. Every other pattern word matches only an identical topic word. matches(pattern: str, topic: str) -> bool is a module level function applying these rules and validating both arguments. Class TopicBus() has subscribe(self, pattern: str, handler: Callable[[str, Any], Any]) -> int, which validates the pattern, requires a callable handler (TypeError), and returns a subscription id starting at 1 and increasing by one per subscription; unsubscribe(self, subscription_id: int) -> bool removes the subscription and returns True, or returns False when the id is unknown; publish(self, topic: str, payload) -> int validates the topic, calls every handler whose pattern matches, in subscription order, with the arguments (topic, payload), and returns the number of handlers called. When a handler raises, the exception is appended to the list attribute errors as the tuple (subscription id, exception), delivery continues with the next handler, and the raising handler still counts as called. The errors list starts empty and keeps entries across publishes. Example: subscribe('orders.*', h1) and subscribe('orders.#', h2): publish('orders.eu', 1) calls both and returns 2, publish('orders.eu.fr', 2) calls only h2 and returns 1, and publish('orders', 3) calls none and returns 0.

## Reference solution (src/solution.py)

```python
from typing import Any, Callable


def _words(text: str, name: str) -> list[str]:
    if not isinstance(text, str):
        raise TypeError(f"{name} must be str")
    words = text.split(".")
    if any(word == "" for word in words):
        raise ValueError(f"{name} has an empty word: {text!r}")
    return words


def _pattern_words(pattern: str) -> list[str]:
    words = _words(pattern, "pattern")
    if "#" in words[:-1]:
        raise ValueError("'#' may appear only as the last word")
    return words


def matches(pattern: str, topic: str) -> bool:
    pwords = _pattern_words(pattern)
    twords = _words(topic, "topic")
    if pwords[-1] == "#":
        pwords = pwords[:-1]
        if len(twords) <= len(pwords):
            return False
        twords = twords[: len(pwords)]
    if len(pwords) != len(twords):
        return False
    return all(p == "*" or p == t for p, t in zip(pwords, twords))


class TopicBus:
    def __init__(self) -> None:
        self._subscriptions: dict[int, tuple[str, Callable[[str, Any], Any]]] = {}
        self._next_id = 1
        self.errors: list[tuple[int, Exception]] = []

    def subscribe(self, pattern: str, handler: Callable[[str, Any], Any]) -> int:
        _pattern_words(pattern)
        if not callable(handler):
            raise TypeError("handler must be callable")
        subscription_id = self._next_id
        self._next_id += 1
        self._subscriptions[subscription_id] = (pattern, handler)
        return subscription_id

    def unsubscribe(self, subscription_id: int) -> bool:
        return self._subscriptions.pop(subscription_id, None) is not None

    def publish(self, topic: str, payload: Any) -> int:
        _words(topic, "topic")
        called = 0
        for subscription_id, (pattern, handler) in list(self._subscriptions.items()):
            if not matches(pattern, topic):
                continue
            called += 1
            try:
                handler(topic, payload)
            except Exception as exc:
                self.errors.append((subscription_id, exc))
        return called
```

## Full test suite (tests/test_solution.py)

```python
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


def test_hash_matches_one_or_more_words_not_zero():
    assert matches("orders.#", "orders") is False
    assert matches("orders.#", "orders.eu") is True
    assert matches("orders.#", "orders.eu.fr.paris") is True
    assert matches("orders.#", "sales.eu") is False


def test_invalid_patterns_raise_value_error():
    bus = TopicBus()
    for bad in ("#.orders", "orders.#.eu", "", "a..b", "a.", ".a"):
        with pytest.raises(ValueError):
            bus.subscribe(bad, lambda t, p: None)
        with pytest.raises(ValueError):
            matches(bad, "a.b")


def test_handlers_run_in_subscription_order_with_arguments():
    bus = TopicBus()
    order = []
    bus.subscribe("t.*", lambda t, p: order.append(("second", t, p)))
    bus.subscribe("#", lambda t, p: order.append(("third", t, p)))
    bus.subscribe("t.x", lambda t, p: order.append(("fourth", t, p)))
    assert bus.publish("t.x", {"k": 1}) == 3
    assert order == [("second", "t.x", {"k": 1}), ("third", "t.x", {"k": 1}), ("fourth", "t.x", {"k": 1})]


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


def test_star_matches_exactly_one_word():
    assert matches("a.*", "a") is False
    assert matches("a.*", "a.b") is True
    assert matches("a.*", "a.b.c") is False
    assert matches("*.b", "a.b") is True
    assert matches("*.b", "b") is False
    assert matches("*", "anything") is True
    assert matches("*", "a.b") is False


def test_subscription_ids_increase_from_one():
    bus = TopicBus()
    ids = [bus.subscribe("a", lambda t, p: None) for _ in range(3)]
    assert ids == [1, 2, 3]
    bus.unsubscribe(2)
    assert bus.subscribe("b", lambda t, p: None) == 4
    assert TopicBus().subscribe("z", lambda t, p: None) == 1


def test_non_callable_handler_raises_type_error():
    bus = TopicBus()
    with pytest.raises(TypeError):
        bus.subscribe("a", None)
    with pytest.raises(TypeError):
        bus.subscribe("a", "handler")
    assert bus.publish("a", 1) == 0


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


def test_publish_with_no_subscribers_and_same_handler_twice():
    bus = TopicBus()
    assert bus.publish("a.b", 1) == 0
    assert bus.errors == []
    h = Sink()
    bus.subscribe("a.b", h)
    bus.subscribe("a.#", h)
    assert bus.publish("a.b", 5) == 2
    assert h.received == [("a.b", 5), ("a.b", 5)]
```
