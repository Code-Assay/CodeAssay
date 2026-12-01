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


def test_worked_example():
    class C:
        @lazy_property
        def value(self):
            return 42

    c = C()
    c.value
    c.value
    assert compute_count(c, "value") == 1
    del c.value
    c.value
    assert compute_count(c, "value") == 2


def test_value_is_cached_after_first_read():
    c = Counter()
    assert c.value == 10
    assert c.value == 10
    assert c.value == 10
    assert c.calls == 1
    assert compute_count(c, "value") == 1


def test_class_access_returns_descriptor():
    assert isinstance(Counter.value, lazy_property)
    assert Counter.value is Counter.__dict__["value"]


def test_assignment_raises_attribute_error():
    c = Counter()
    with pytest.raises(AttributeError):
        c.value = 5
    assert c.value == 10
    with pytest.raises(AttributeError):
        c.value = 6
    assert c.value == 10


def test_cache_is_per_instance():
    a = Counter()
    b = Counter()
    assert a.value == 10
    assert b.value == 10
    assert a.calls == 1 and b.calls == 1
    del a.value
    assert a.value == 20
    assert b.value == 10
    assert compute_count(a, "value") == 2
    assert compute_count(b, "value") == 1


def test_delete_when_not_cached_raises_attribute_error():
    c = Counter()
    with pytest.raises(AttributeError):
        del c.value
    c.value
    del c.value
    with pytest.raises(AttributeError):
        del c.value


def test_works_with_slots_including_dict():
    s = Slotted(21)
    assert s.doubled == 42
    s.seed = 100
    assert s.doubled == 42
    assert compute_count(s, "doubled") == 1
    del s.doubled
    assert s.doubled == 200
    assert compute_count(s, "doubled") == 2


def test_compute_count_unknown_name_raises_attribute_error():
    c = Counter()
    with pytest.raises(AttributeError):
        compute_count(c, "calls")
    with pytest.raises(AttributeError):
        compute_count(c, "missing")


def test_non_callable_raises_type_error():
    with pytest.raises(TypeError):
        lazy_property(42)
    with pytest.raises(TypeError):
        lazy_property(None)


def test_compute_count_is_zero_before_first_read():
    c = Counter()
    assert compute_count(c, "value") == 0
    assert compute_count(c, "nothing") == 0
    c.value
    assert compute_count(c, "value") == 1
    assert compute_count(c, "nothing") == 0


def test_delete_then_recompute_then_cache_again():
    ticker = itertools.count(1)

    class T:
        @lazy_property
        def tick(self):
            return next(ticker)

    t = T()
    assert t.tick == 1
    del t.tick
    assert t.tick == 2
    assert t.tick == 2
    assert compute_count(t, "tick") == 2


def test_none_result_is_cached():
    c = Counter()
    assert c.nothing is None
    assert c.nothing is None
    assert c.calls == 1
    assert compute_count(c, "nothing") == 1


def test_compute_count_uses_the_most_derived_definition():
    class Base:
        @lazy_property
        def value(self):
            return 1

    class Child(Base):
        value = 42

    child = Child()
    assert child.value == 42
    with pytest.raises(AttributeError):
        compute_count(child, "value")
    assert compute_count(Base(), "value") == 0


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
