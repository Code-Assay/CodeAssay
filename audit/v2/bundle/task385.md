# task385: Rate Limit Headers Builder

## Description

Implement class RateLimitWindow(limit: int, window_seconds: int) with method hit(key: str, now: int) -> dict implementing a fixed window rate limiter. The constructor raises ValueError unless limit and window_seconds are both ints (a bool does not count) greater than 0. hit records one request for key at Unix time now and returns a dict. now must be an int that is not a bool, otherwise ValueError. The current window starts at now - (now % window_seconds) and ends at that start plus window_seconds. Counts are kept per (key, window start); before counting, every stored entry whose window start is earlier than the current start is discarded, for every key. The count for (key, current start) is then increased by one. The result holds 'allowed': True when the count is at most limit and False otherwise; 'X-RateLimit-Limit': limit; 'X-RateLimit-Remaining': max(0, limit - count); 'X-RateLimit-Reset': the number of seconds from now until the window ends (window start plus window_seconds minus now); and, only when allowed is False, 'Retry-After' equal to the reset value. All header values are ints. Example: with limit 2 and window_seconds 60, three hits for key 'k' at now 0, 1, and 2 return X-RateLimit-Remaining 1, 0, and 0, the first two with allowed True and no Retry-After, and the third with allowed False, X-RateLimit-Reset 58, and Retry-After 58; a fourth hit at now 60 starts a new window and returns allowed True with X-RateLimit-Remaining 1 and X-RateLimit-Reset 60.

## Reference solution (src/solution.py)

```python
def _positive_int(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive int")
    return value


class RateLimitWindow:
    def __init__(self, limit: int, window_seconds: int) -> None:
        self.limit = _positive_int(limit, "limit")
        self.window_seconds = _positive_int(window_seconds, "window_seconds")
        self._counts: dict[tuple[str, int], int] = {}

    def hit(self, key: str, now: int) -> dict:
        if isinstance(now, bool) or not isinstance(now, int):
            raise ValueError("now must be an int")
        start = now - (now % self.window_seconds)
        self._counts = {k: v for k, v in self._counts.items() if k[1] >= start}
        count = self._counts.get((key, start), 0) + 1
        self._counts[(key, start)] = count
        reset = start + self.window_seconds - now
        allowed = count <= self.limit
        headers = {
            "allowed": allowed,
            "X-RateLimit-Limit": self.limit,
            "X-RateLimit-Remaining": max(0, self.limit - count),
            "X-RateLimit-Reset": reset,
        }
        if not allowed:
            headers["Retry-After"] = reset
        return headers
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import RateLimitWindow


def test_example_from_description():
    window = RateLimitWindow(2, 60)
    first = window.hit("k", 0)
    second = window.hit("k", 1)
    third = window.hit("k", 2)
    assert (first["allowed"], first["X-RateLimit-Remaining"]) == (True, 1)
    assert (second["allowed"], second["X-RateLimit-Remaining"]) == (True, 0)
    assert "Retry-After" not in first and "Retry-After" not in second
    assert third == {
        "allowed": False,
        "X-RateLimit-Limit": 2,
        "X-RateLimit-Remaining": 0,
        "X-RateLimit-Reset": 58,
        "Retry-After": 58,
    }
    fourth = window.hit("k", 60)
    assert (fourth["allowed"], fourth["X-RateLimit-Remaining"], fourth["X-RateLimit-Reset"]) == (True, 1, 60)


def test_keys_are_counted_independently():
    window = RateLimitWindow(1, 10)
    assert window.hit("a", 0)["allowed"] is True
    assert window.hit("b", 0)["allowed"] is True
    assert window.hit("a", 1)["allowed"] is False
    assert window.hit("b", 1)["allowed"] is False
    assert window.hit("c", 2)["X-RateLimit-Remaining"] == 0


def test_invalid_limit_raises_value_error():
    for bad in (0, -1, True, "2", 2.0, None):
        with pytest.raises(ValueError):
            RateLimitWindow(bad, 60)


def test_window_boundaries_and_alignment():
    window = RateLimitWindow(1, 60)
    assert window.hit("k", 0)["allowed"] is True
    assert window.hit("k", 59)["allowed"] is False
    assert window.hit("k", 60)["allowed"] is True
    fresh = RateLimitWindow(5, 60)
    result = fresh.hit("k", 125)
    assert result["X-RateLimit-Reset"] == 55
    assert fresh.hit("k", 179)["X-RateLimit-Reset"] == 1
    assert fresh.hit("k", 180)["X-RateLimit-Reset"] == 60


def test_invalid_window_seconds_raises_value_error():
    for bad in (0, -60, True, "60", 1.5):
        with pytest.raises(ValueError):
            RateLimitWindow(2, bad)


def test_limit_one_exact_boundary():
    window = RateLimitWindow(1, 30)
    first = window.hit("k", 5)
    assert first["allowed"] is True
    assert first["X-RateLimit-Remaining"] == 0
    assert "Retry-After" not in first
    second = window.hit("k", 6)
    assert second["allowed"] is False
    assert second["Retry-After"] == 24
    assert second["X-RateLimit-Remaining"] == 0


def test_reset_counts_down_within_a_window():
    window = RateLimitWindow(10, 60)
    assert window.hit("k", 0)["X-RateLimit-Reset"] == 60
    assert window.hit("k", 30)["X-RateLimit-Reset"] == 30
    assert window.hit("k", 59)["X-RateLimit-Reset"] == 1
    assert window.hit("k", 59)["X-RateLimit-Remaining"] == 6


def test_now_must_be_a_plain_int():
    window = RateLimitWindow(2, 60)
    for bad in (1.5, True, "0", None):
        with pytest.raises(ValueError):
            window.hit("k", bad)


def test_new_window_restarts_the_count():
    window = RateLimitWindow(2, 60)
    window.hit("k", 0)
    window.hit("k", 1)
    assert window.hit("k", 2)["allowed"] is False
    assert window.hit("k", 60)["X-RateLimit-Remaining"] == 1
    later = window.hit("k", 61)
    assert later["allowed"] is True
    assert later["X-RateLimit-Remaining"] == 0
    assert window.hit("k", 62)["allowed"] is False


def test_remaining_never_goes_below_zero_and_retry_after_tracks_now():
    window = RateLimitWindow(2, 100)
    for now in (0, 1, 2):
        window.hit("k", now)
    fourth = window.hit("k", 10)
    fifth = window.hit("k", 40)
    assert fourth["X-RateLimit-Remaining"] == 0
    assert fifth["X-RateLimit-Remaining"] == 0
    assert fourth["Retry-After"] == 90
    assert fifth["Retry-After"] == 60
    assert fifth["allowed"] is False


def test_one_second_window():
    window = RateLimitWindow(1, 1)
    assert window.hit("k", 7)["allowed"] is True
    assert window.hit("k", 7)["allowed"] is False
    assert window.hit("k", 8)["allowed"] is True
    assert window.hit("k", 8)["X-RateLimit-Reset"] == 1


def test_constructor_rejects_floats_and_bools_even_when_positive():
    with pytest.raises(ValueError):
        RateLimitWindow(2.0, 60)
    with pytest.raises(ValueError):
        RateLimitWindow(2, True)
    window = RateLimitWindow(True + 1, 60)
    assert window.hit("k", 0)["X-RateLimit-Limit"] == 2


def test_header_values_are_ints_and_limit_is_echoed():
    window = RateLimitWindow(3, 45)
    result = window.hit("k", 100)
    assert result["X-RateLimit-Limit"] == 3
    assert result["X-RateLimit-Remaining"] == 2
    assert result["X-RateLimit-Reset"] == 35
    for name in ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"):
        assert type(result[name]) is int
    assert result["allowed"] is True


def test_old_windows_are_discarded_for_every_key():
    window = RateLimitWindow(1, 60)
    assert window.hit("a", 0)["allowed"] is True
    assert window.hit("a", 1)["allowed"] is False
    assert window.hit("b", 60)["allowed"] is True
    assert window.hit("a", 61)["allowed"] is True
    assert window.hit("b", 62)["allowed"] is False


def test_pruning_is_observable_when_an_earlier_time_is_revisited():
    window = RateLimitWindow(1, 60)
    assert window.hit("a", 0)["allowed"] is True
    assert window.hit("a", 1)["allowed"] is False
    assert window.hit("b", 60)["allowed"] is True
    # the (a, 0) entry was discarded when b advanced the window, so a count
    # for that window starts again from zero
    assert window.hit("a", 5)["allowed"] is True
    assert window.hit("a", 6)["allowed"] is False
```
