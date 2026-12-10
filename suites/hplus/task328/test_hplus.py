import pytest

from src.solution import TopicBus, matches


def test_rule01_empty_topic_raises_value_error():
    """Rule 1: an empty topic [...] raises ValueError"""
    with pytest.raises(ValueError):
        matches("stock.*", "")
    bus = TopicBus()
    bus.subscribe("stock.*", lambda topic, payload: None)
    with pytest.raises(ValueError):
        bus.publish("", "tick")


def test_rule02_topic_with_empty_word_raises_value_error():
    """Rule 2: or an empty word (for example 'a..b' or 'a.') raises ValueError"""
    bus = TopicBus()
    bus.subscribe("stock.#", lambda topic, payload: None)
    for bad in ("stock..eu", "stock.eu."):
        with pytest.raises(ValueError):
            matches("stock.#", bad)
        with pytest.raises(ValueError):
            bus.publish(bad, 7)


def test_rule03_pattern_that_is_empty_or_has_an_empty_word_raises_value_error():
    """Rule 3: A pattern has the same shape"""
    bus = TopicBus()
    for bad in ("", "stock..*", "stock.*."):
        with pytest.raises(ValueError):
            matches(bad, "stock.eu")
        with pytest.raises(ValueError):
            bus.subscribe(bad, lambda topic, payload: None)


def test_rule06_hash_before_the_last_word_raises_value_error():
    """Rule 6: '#' may appear only as the last word of the pattern, else ValueError"""
    bus = TopicBus()
    for bad in ("#.eu", "stock.#.eu", "#.#"):
        with pytest.raises(ValueError):
            matches(bad, "stock.eu")
        with pytest.raises(ValueError):
            bus.subscribe(bad, lambda topic, payload: None)


def test_rule09_matches_validates_pattern_and_topic():
    """Rule 9: matches(pattern: str, topic: str) [...] validating both arguments"""
    with pytest.raises(ValueError):
        matches("news..sport", "news.sport")
    with pytest.raises(ValueError):
        matches("#.sport", "news.sport")
    with pytest.raises(ValueError):
        matches("news.*", "news.")
    with pytest.raises(ValueError):
        matches("news", "news..sport.live")


def test_rule10_subscribe_validates_the_pattern():
    """Rule 10: subscribe(self, pattern: str, handler: Callable[[str, Any], Any]) [...] validates the pattern"""
    bus = TopicBus()
    for bad in ("", "news..sport", "news.", "#.sport"):
        with pytest.raises(ValueError):
            bus.subscribe(bad, lambda topic, payload: None)


def test_rule12_first_subscription_id_is_one():
    """Rule 12: returns a subscription id starting at 1"""
    bus = TopicBus()
    assert bus.subscribe("alerts.#", lambda topic, payload: None) == 1


def test_rule13_subscription_ids_increase_by_one():
    """Rule 13: and increasing by one per subscription"""
    bus = TopicBus()
    first = bus.subscribe("alerts.#", lambda topic, payload: None)
    later = [bus.subscribe("alerts.*", lambda topic, payload: None) for _ in range(4)]
    assert later == [first + 1, first + 2, first + 3, first + 4]


def test_rule17_publish_validates_the_topic_without_subscriptions():
    """Rule 17: publish(self, topic: str, payload) [...] validates the topic"""
    bus = TopicBus()
    for bad in ("", "news..sport", "news."):
        with pytest.raises(ValueError):
            bus.publish(bad, None)


def test_rule22_exception_of_a_handler_is_appended_to_errors():
    """Rule 22: When a handler raises, the exception is appended to the list attribute errors"""
    bus = TopicBus()

    def failing(topic, payload):
        raise KeyError("missing")

    bus.subscribe("jobs.#", failing)
    bus.publish("jobs.nightly.backup", {"id": 9})
    assert isinstance(bus.errors, list)
    assert len(bus.errors) == 1


def test_rule23_error_entry_is_tuple_of_subscription_id_and_exception():
    """Rule 23: as the tuple (subscription id, exception)"""
    bus = TopicBus()
    raised = LookupError("no such job")

    def failing(topic, payload):
        raise raised

    bus.subscribe("jobs.*", lambda topic, payload: None)
    failing_id = bus.subscribe("jobs.#", failing)
    bus.publish("jobs.nightly", 4)
    assert len(bus.errors) == 1
    entry = bus.errors[0]
    assert isinstance(entry, tuple)
    assert len(entry) == 2
    assert entry[0] == failing_id
    assert entry[1] is raised


def test_rule24_delivery_continues_after_a_handler_raises():
    """Rule 24: delivery continues with the next handler"""
    bus = TopicBus()
    seen = []

    def failing(topic, payload):
        raise ZeroDivisionError("bad handler")

    bus.subscribe("jobs.#", lambda topic, payload: seen.append("before"))
    bus.subscribe("jobs.#", failing)
    bus.subscribe("jobs.*.done", lambda topic, payload: seen.append("after one"))
    bus.subscribe("#", lambda topic, payload: seen.append("after two"))
    bus.publish("jobs.backup.done", None)
    assert sorted(seen) == ["after one", "after two", "before"]


def test_rule25_raising_handler_counts_as_called():
    """Rule 25: and the raising handler still counts as called"""
    bus = TopicBus()

    def failing(topic, payload):
        raise ArithmeticError("bad payload")

    bus.subscribe("jobs.#", failing)
    assert bus.publish("jobs.nightly", 1) == 1
    bus.subscribe("jobs.*", lambda topic, payload: None)
    bus.subscribe("jobs.nightly", failing)
    assert bus.publish("jobs.nightly", 2) == 3


def test_rule27_errors_are_kept_across_publishes():
    """Rule 27: and keeps entries across publishes"""
    bus = TopicBus()

    def failing(topic, payload):
        raise OverflowError(payload)

    bus.subscribe("jobs.#", failing)
    bus.publish("jobs.one", 1)
    bus.publish("other.topic", 2)
    bus.publish("jobs.two", 3)
    assert len(bus.errors) == 2
    bus.publish("other.topic", 4)
    assert len(bus.errors) == 2
