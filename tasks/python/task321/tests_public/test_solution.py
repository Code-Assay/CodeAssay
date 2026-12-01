import itertools

import pytest

from src.solution import compute_count, lazy_property


class Counter:
    def __init__(self):
        self.calls = 0

    @lazy_property
    def value(self):
        self.calls += 1
        return self.calls * 10

    @lazy_property
    def nothing(self):
        self.calls += 1
        return None


class Slotted:
    __slots__ = ("__dict__", "seed")

    def __init__(self, seed):
        self.seed = seed

    @lazy_property
    def doubled(self):
        return self.seed * 2


def test_value_is_cached_after_first_read():
    c = Counter()
    assert c.value == 10
    assert c.value == 10
    assert c.value == 10
    assert c.calls == 1
    assert compute_count(c, "value") == 1


def test_assignment_raises_attribute_error():
    c = Counter()
    with pytest.raises(AttributeError):
        c.value = 5
    assert c.value == 10
    with pytest.raises(AttributeError):
        c.value = 6
    assert c.value == 10


def test_delete_when_not_cached_raises_attribute_error():
    c = Counter()
    with pytest.raises(AttributeError):
        del c.value
    c.value
    del c.value
    with pytest.raises(AttributeError):
        del c.value


def test_compute_count_unknown_name_raises_attribute_error():
    c = Counter()
    with pytest.raises(AttributeError):
        compute_count(c, "calls")
    with pytest.raises(AttributeError):
        compute_count(c, "missing")


def test_compute_count_is_zero_before_first_read():
    c = Counter()
    assert compute_count(c, "value") == 0
    assert compute_count(c, "nothing") == 0
    c.value
    assert compute_count(c, "value") == 1
    assert compute_count(c, "nothing") == 0


def test_none_result_is_cached():
    c = Counter()
    assert c.nothing is None
    assert c.nothing is None
    assert c.calls == 1
    assert compute_count(c, "nothing") == 1


def test_a_getter_that_raises_is_counted_and_retried():
    calls = []

    class C:
        @lazy_property
        def value(self):
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError("first time fails")
            return 5

    c = C()
    with pytest.raises(RuntimeError):
        c.value
    assert compute_count(c, "value") == 1
    assert c.value == 5
    assert c.value == 5
    assert compute_count(c, "value") == 2
