import pytest

from src.solution import RateLimitWindow


def test_keys_are_counted_independently():
    window = RateLimitWindow(1, 10)
    assert window.hit("a", 0)["allowed"] is True
    assert window.hit("b", 0)["allowed"] is True
    assert window.hit("a", 1)["allowed"] is False
    assert window.hit("b", 1)["allowed"] is False
    assert window.hit("c", 2)["X-RateLimit-Remaining"] == 0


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


def test_now_must_be_a_plain_int():
    window = RateLimitWindow(2, 60)
    for bad in (1.5, True, "0", None):
        with pytest.raises(ValueError):
            window.hit("k", bad)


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


def test_constructor_rejects_floats_and_bools_even_when_positive():
    with pytest.raises(ValueError):
        RateLimitWindow(2.0, 60)
    with pytest.raises(ValueError):
        RateLimitWindow(2, True)
    window = RateLimitWindow(True + 1, 60)
    assert window.hit("k", 0)["X-RateLimit-Limit"] == 2


def test_old_windows_are_discarded_for_every_key():
    window = RateLimitWindow(1, 60)
    assert window.hit("a", 0)["allowed"] is True
    assert window.hit("a", 1)["allowed"] is False
    assert window.hit("b", 60)["allowed"] is True
    assert window.hit("a", 61)["allowed"] is True
    assert window.hit("b", 62)["allowed"] is False
