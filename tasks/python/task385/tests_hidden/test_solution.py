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


def test_invalid_limit_raises_value_error():
    for bad in (0, -1, True, "2", 2.0, None):
        with pytest.raises(ValueError):
            RateLimitWindow(bad, 60)


def test_invalid_window_seconds_raises_value_error():
    for bad in (0, -60, True, "60", 1.5):
        with pytest.raises(ValueError):
            RateLimitWindow(2, bad)


def test_reset_counts_down_within_a_window():
    window = RateLimitWindow(10, 60)
    assert window.hit("k", 0)["X-RateLimit-Reset"] == 60
    assert window.hit("k", 30)["X-RateLimit-Reset"] == 30
    assert window.hit("k", 59)["X-RateLimit-Reset"] == 1
    assert window.hit("k", 59)["X-RateLimit-Remaining"] == 6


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


def test_one_second_window():
    window = RateLimitWindow(1, 1)
    assert window.hit("k", 7)["allowed"] is True
    assert window.hit("k", 7)["allowed"] is False
    assert window.hit("k", 8)["allowed"] is True
    assert window.hit("k", 8)["X-RateLimit-Reset"] == 1


def test_header_values_are_ints_and_limit_is_echoed():
    window = RateLimitWindow(3, 45)
    result = window.hit("k", 100)
    assert result["X-RateLimit-Limit"] == 3
    assert result["X-RateLimit-Remaining"] == 2
    assert result["X-RateLimit-Reset"] == 35
    for name in ("X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"):
        assert type(result[name]) is int
    assert result["allowed"] is True


def test_pruning_is_observable_when_an_earlier_time_is_revisited():
    window = RateLimitWindow(1, 60)
    assert window.hit("a", 0)["allowed"] is True
    assert window.hit("a", 1)["allowed"] is False
    assert window.hit("b", 60)["allowed"] is True
    # the (a, 0) entry was discarded when b advanced the window, so a count
    # for that window starts again from zero
    assert window.hit("a", 5)["allowed"] is True
    assert window.hit("a", 6)["allowed"] is False
