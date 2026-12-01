import threading

import pytest

from src.solution import NonceRegistry


def test_size_and_seen():
    r = NonceRegistry(10)
    assert r.size == 0 and r.seen("a") is False
    r.check_and_store("a", 5, 5)
    assert r.size == 1 and r.seen("a") is True


def test_window_boundaries_are_inclusive_both_directions():
    r = NonceRegistry(30)
    assert r.check_and_store("past", 70, 100) is True
    assert r.check_and_store("future", 130, 100) is True
    assert r.check_and_store("too_old", 69, 100) is False
    assert r.check_and_store("too_new", 131, 100) is False


def test_non_int_times_raise_type_error():
    r = NonceRegistry(30)
    with pytest.raises(TypeError):
        r.check_and_store("n", 1.0, 1)
    with pytest.raises(TypeError):
        r.check_and_store("n", 1, True)
    with pytest.raises(TypeError):
        r.purge("now")


def test_rejected_nonce_is_not_stored_and_does_not_block_later_use():
    r = NonceRegistry(30)
    assert r.check_and_store("n", 0, 100) is False
    assert r.size == 0
    assert r.check_and_store("n", 100, 100) is True


def test_purge_returns_zero_when_nothing_is_stale():
    r = NonceRegistry(30)
    r.check_and_store("a", 100, 100)
    assert r.purge(100) == 0
    assert r.purge(130) == 0
    assert r.purge(131) == 1


def test_window_of_one_second_is_allowed():
    registry = NonceRegistry(1)
    assert registry.check_and_store("n1", 10, 10) is True
    assert registry.check_and_store("n1", 10, 10) is False
