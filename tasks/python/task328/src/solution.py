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
