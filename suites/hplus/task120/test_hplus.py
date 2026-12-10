import time

from src.solution import TTLCache


def test_rule06_stale_entry_is_dropped_before_a_live_one():
    """Rule 6: When the cache is full, expired entries are reclaimed first [...] (so a stale entry is dropped before any live one)"""
    c = TTLCache(2, 2)
    c.set("stale", 1)
    time.sleep(2.2)  # "stale" has expired now, whatever the load of the machine
    begin = time.monotonic()
    c.set("m", 2)
    c.set("n", 3)  # the cache is full: one stale entry and one live entry
    got = c.get("m")
    # "m" lives for 2 seconds. If the machine stalled for half of that, nothing is asserted.
    if time.monotonic() - begin < 1.0:
        assert got == 2


def test_rule07_oldest_entry_is_evicted_when_full():
    """Rule 7: then the oldest remaining entry is evicted"""
    c = TTLCache(300, 3)
    c.set("p", "first")
    c.set("q", "second")
    c.set("r", "third")
    c.set("s", "fourth")
    assert c.get("p") is None
    assert c.get("q") == "second"
    assert c.get("r") == "third"
    assert c.get("s") == "fourth"
    c.set("t", "fifth")
    assert c.get("q") is None
    assert c.get("r") == "third"
    assert c.get("t") == "fifth"


def test_rule09_worked_example():
    """Rule 9: Example: c=TTLCache(1,10); c.set("x",1); c.get("x") -> 1"""
    c = TTLCache(1, 10)
    begin = time.monotonic()
    c.set("x", 1)
    got = c.get("x")
    # "x" lives for 1 second. If the machine stalled for half of that, nothing is asserted.
    if time.monotonic() - begin < 0.5:
        assert got == 1
