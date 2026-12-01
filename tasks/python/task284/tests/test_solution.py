import math
import random
import statistics
import time

import pytest

from src.solution import StreamingMedian


def test_worked_example():
    s = StreamingMedian()
    for x in (5, 15, 1, 3):
        s.add(x)
    assert s.median == 4.0
    s.remove(15)
    assert s.median == 3
    s.remove(1)
    s.remove(3)
    assert s.median == 5
    assert s.count == 1


def test_single_and_two_values():
    s = StreamingMedian()
    s.add(7)
    assert s.median == 7
    s.add(9)
    assert s.median == 8.0
    assert s.count == 2


def test_empty_median_raises_value_error():
    with pytest.raises(ValueError):
        StreamingMedian().median


def test_duplicates_removed_one_at_a_time():
    s = StreamingMedian()
    for x in (2, 2, 2, 8):
        s.add(x)
    assert s.median == 2.0
    s.remove(2)
    assert s.median == 2.0
    s.remove(2)
    assert s.median == 5.0
    assert s.count == 2


def test_remove_absent_value_raises_key_error():
    s = StreamingMedian()
    s.add(1)
    with pytest.raises(KeyError):
        s.remove(2)
    s.remove(1)
    with pytest.raises(KeyError):
        s.remove(1)
    assert s.count == 0


def test_nan_bool_and_str_raise_value_error():
    s = StreamingMedian()
    for bad in (math.nan, True, "3"):
        with pytest.raises(ValueError):
            s.add(bad)


def test_matches_sorted_copy_under_random_adds_and_removes():
    rng = random.Random(11)
    s = StreamingMedian()
    values = []
    start = time.perf_counter()
    for i in range(12_000):
        if values and i % 6 == 5:
            x = values.pop(rng.randrange(len(values)))
            s.remove(x)
        else:
            x = rng.randint(-500, 500)
            values.append(x)
            s.add(x)
        if i % 100 == 0 and values:
            assert s.median == statistics.median(values)
            assert s.count == len(values)
    assert time.perf_counter() - start < 2.0


def test_no_sorted_list_of_all_values_is_kept():
    s = StreamingMedian()
    for x in range(50):
        s.add(x)
    stored = list(getattr(s, "__dict__", {}).values())
    for cls in type(s).__mro__:
        slots = getattr(cls, "__slots__", ())
        for name in ((slots,) if isinstance(slots, str) else slots):
            if name not in ("__dict__", "__weakref__") and hasattr(s, name):
                stored.append(getattr(s, name))
    assert all(list(v) != sorted(range(50)) for v in stored if isinstance(v, (list, tuple)))
    assert s.median == 24.5 and s.count == 50


def test_removing_the_current_median_shifts_it():
    s = StreamingMedian()
    for x in (1, 2, 3, 4, 5):
        s.add(x)
    s.remove(3)
    assert s.median == 3.0
    s.remove(4)
    assert s.median == 2


def test_floats_and_negative_values():
    s = StreamingMedian()
    for x in (-1.5, 0.5, 2.5):
        s.add(x)
    assert s.median == 0.5
    s.add(-10)
    assert s.median == -0.5


def test_remove_everything_then_add_again():
    s = StreamingMedian()
    for x in (4, 8):
        s.add(x)
    s.remove(4)
    s.remove(8)
    with pytest.raises(ValueError):
        s.median
    s.add(1)
    assert s.median == 1 and s.count == 1


def test_removing_the_same_value_twice_raises_key_error():
    low_side = StreamingMedian()
    for x in (1, 2, 3, 4, 5):
        low_side.add(x)
    low_side.remove(1)
    assert low_side.median == 3.5
    with pytest.raises(KeyError):
        low_side.remove(1)
    assert low_side.count == 4
    high_side = StreamingMedian()
    for x in (1, 2, 3, 4, 5):
        high_side.add(x)
    high_side.remove(5)
    assert high_side.median == 2.5
    with pytest.raises(KeyError):
        high_side.remove(5)
    assert high_side.count == 4
