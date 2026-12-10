import threading

import pytest

from src.solution import NonceRegistry


def test_rule06_stored_timestamp_is_the_timestamp_argument():
    """Rule 6: with its timestamp"""
    early = NonceRegistry(30)
    assert early.check_and_store("early", 75, 100) is True
    assert early.purge(106) == 1
    ahead = NonceRegistry(30)
    assert ahead.check_and_store("ahead", 125, 100) is True
    assert ahead.purge(131) == 0


def test_rule07_timestamp_too_far_in_the_future_is_refused():
    """Rule 7: abs(now - timestamp)"""
    r = NonceRegistry(10)
    assert r.check_and_store("ahead", 500, 400) is False
    assert r.check_and_store("near", 62, 50) is False


def test_rule08_timestamp_exactly_at_the_window_is_accepted():
    """Rule 8: <= window_seconds"""
    r = NonceRegistry(5)
    assert r.check_and_store("back", 995, 1000) is True
    assert r.check_and_store("ahead", 1005, 1000) is True
    one = NonceRegistry(1)
    assert one.check_and_store("x", 9, 10) is True


def test_rule14_float_or_str_time_raises_type_error():
    """Rule 14: a non-int timestamp or now [...] raises TypeError"""
    r = NonceRegistry(30)
    with pytest.raises(TypeError):
        r.check_and_store("req", 100.0, 100)
    with pytest.raises(TypeError):
        r.check_and_store("req", 100, 100.5)
    with pytest.raises(TypeError):
        r.check_and_store("req", "100", 100)


def test_rule15_bool_time_raises_type_error():
    """Rule 15: (bool included)"""
    r = NonceRegistry(30)
    with pytest.raises(TypeError):
        r.check_and_store("req", True, 1)
    with pytest.raises(TypeError):
        r.check_and_store("req", 0, False)
    with pytest.raises(TypeError):
        r.check_and_store("req", True, True)


def test_rule22_same_nonce_from_8_threads_is_accepted_once():
    """Rule 22: All methods are thread-safe under one lock: a test starts 8 threads that present the same nonce simultaneously and exactly one of them receives True"""
    registry = NonceRegistry(60)
    # Stored nonces that no purge of this test removes. With them a call of
    # purge takes long enough for the threads to meet inside it.
    for k in range(20000):
        registry.check_and_store(f"stored-{k}", 50, 50)
    rounds = 120
    start = threading.Barrier(8)
    finished = []
    errors = []
    report_lock = threading.Lock()

    def worker(number):
        try:
            start.wait(timeout=10.0)
        except threading.BrokenBarrierError:
            pass
        shared, own = [], []
        try:
            for k in range(rounds):
                registry.purge(50)
                shared.append(registry.check_and_store(f"shared-{k}", 50, 50))
                own.append(registry.check_and_store(f"own-{number}-{k}", 50, 50))
        except Exception as exc:
            with report_lock:
                errors.append(exc)
            return
        with report_lock:
            finished.append((shared, own))

    threads = [threading.Thread(target=worker, args=(number,), daemon=True) for number in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=60.0)
    # No call raised, and all 8 threads came to their end.
    assert errors == []
    assert len(finished) == 8
    # A nonce that all 8 threads presented was accepted in exactly one of them.
    for k in range(rounds):
        assert [shared[k] for shared, _ in finished].count(True) == 1
    # A nonce that one thread alone presented was accepted.
    for _, own in finished:
        assert own == [True] * rounds
