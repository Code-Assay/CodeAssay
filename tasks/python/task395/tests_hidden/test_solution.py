import threading
import time
from collections import Counter

import pytest

from src.solution import download_all


def flaky(failures: dict):
    counts = Counter()
    lock = threading.Lock()

    def fetch(url):
        with lock:
            counts[url] += 1
            n = counts[url]
        if n <= failures.get(url, 0):
            raise OSError(f"{url} attempt {n}")
        return f"data-{url}".encode()
    return fetch, counts


def test_worked_example():
    fetch, counts = flaky({"b": 2})
    result = download_all(["a", "b", "a"], fetch, workers=2)
    assert result == {"a": b"data-a", "b": b"data-b"}
    assert counts == {"a": 1, "b": 3}
    fetch, counts = flaky({"b": 2})
    result = download_all(["a", "b"], fetch, workers=2, retries=1)
    assert result["a"] == b"data-a"
    assert isinstance(result["b"], OSError) and str(result["b"]) == "b attempt 2"
    assert counts["b"] == 2


def test_empty_and_order_of_keys():
    fetch, _ = flaky({})
    assert download_all([], fetch, 3) == {}
    result = download_all(["z", "y", "z", "x", "y"], fetch, 1)
    assert list(result) == ["z", "y", "x"]


def test_retry_stops_at_first_success():
    fetch, counts = flaky({"a": 1})
    result = download_all(["a"], fetch, 1, retries=5)
    assert result["a"] == b"data-a"
    assert counts["a"] == 2


def test_workers_actually_run_in_parallel():
    barrier = threading.Barrier(3, timeout=2)

    def fetch(url):
        barrier.wait()
        return url.encode()

    result = download_all(["a", "b", "c"], fetch, workers=3)
    assert result == {"a": b"a", "b": b"b", "c": b"c"}


def test_each_url_keeps_its_own_retry_budget():
    fetch, counts = flaky({"a": 2, "b": 3, "c": 0})
    result = download_all(["a", "b", "c"], fetch, 2, retries=2)
    assert result["a"] == b"data-a"
    assert isinstance(result["b"], OSError)
    assert result["c"] == b"data-c"
    assert counts == {"a": 3, "b": 3, "c": 1}


def test_exception_types_other_than_oserror_are_retried_too():
    calls = []

    def fetch(url):
        calls.append(url)
        if len(calls) < 3:
            raise ValueError("no")
        return b"ok"

    assert download_all(["v"], fetch, 1, retries=2) == {"v": b"ok"}
    assert len(calls) == 3
