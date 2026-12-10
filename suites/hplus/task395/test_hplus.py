import threading

import pytest

from src.solution import download_all


def test_rule01_urls_that_are_not_a_list_of_str_raise_type_error():
    """Rule 1: urls must be a list of str (TypeError otherwise)"""
    for urls in ("xy", ("x", "y"), ["x", 5], ["x", None]):
        with pytest.raises(TypeError):
            download_all(urls, lambda url: b"x", 2)


def test_rule02_workers_that_are_not_an_int_of_at_least_one_raise_value_error():
    """Rule 2: workers must be an int >= 1 [...] (ValueError otherwise)"""
    for workers in (2.0, 0, -3):
        with pytest.raises(ValueError):
            download_all(["x", "y"], lambda url: b"x", workers)


def test_rule03_retries_that_are_not_an_int_of_at_least_zero_raise_value_error():
    """Rule 3: retries an int >= 0 [...] (ValueError otherwise)"""
    for retries in (-1, -4, 2.5):
        with pytest.raises(ValueError):
            download_all(["x", "y"], lambda url: b"x", 2, retries)


def test_rule04_bool_workers_and_bool_retries_raise_value_error():
    """Rule 4: both with bool excluded"""
    with pytest.raises(ValueError):
        download_all(["x", "y"], lambda url: b"x", True)
    for retries in (False, True):
        with pytest.raises(ValueError):
            download_all(["x", "y"], lambda url: b"x", 2, retries)


def test_rule05_fetch_that_is_not_callable_raises_type_error():
    """Rule 5: fetch must be callable (TypeError)"""
    for fetch in (None, 42, b"x"):
        with pytest.raises(TypeError):
            download_all(["x", "y"], fetch, 2)


def test_rule06_no_more_than_workers_fetches_at_the_same_time():
    """Rule 6: Distinct urls are fetched with a concurrent.futures.ThreadPoolExecutor created with max_workers=workers [...] so at most workers fetches run at the same time"""
    lock = threading.Lock()
    state = {"active": 0, "peak": 0}
    too_many = threading.Event()

    def fetch(url):
        with lock:
            state["active"] += 1
            state["peak"] = max(state["peak"], state["active"])
            if state["active"] > 2:
                too_many.set()
        too_many.wait(0.25)
        with lock:
            state["active"] -= 1
        return b"x"

    download_all(["u1", "u2", "u3", "u4"], fetch, workers=2)
    assert state["peak"] <= 2


def test_rule17_worked_example():
    """Rule 17: Example: with fetch returning b'ok' for 'a' and raising OSError twice then returning b'late' for 'b', download_all(['a', 'b', 'a'], fetch, workers=2) == {'a': b'ok', 'b': b'late'} and fetch was called three times for 'b'; with retries=1 the result for 'b' is the second OSError instance"""

    def make_fetch():
        lock = threading.Lock()
        calls = []
        errors = []

        def fetch(url):
            with lock:
                calls.append(url)
                n = calls.count(url)
            if url == "b" and n <= 2:
                error = OSError(f"attempt {n}")
                with lock:
                    errors.append(error)
                raise error
            return b"ok" if url == "a" else b"late"

        return fetch, calls, errors

    fetch, calls, errors = make_fetch()
    assert download_all(["a", "b", "a"], fetch, workers=2) == {"a": b"ok", "b": b"late"}
    assert calls.count("b") == 3
    fetch, calls, errors = make_fetch()
    result = download_all(["a", "b", "a"], fetch, workers=2, retries=1)
    assert result["b"] is errors[1]
