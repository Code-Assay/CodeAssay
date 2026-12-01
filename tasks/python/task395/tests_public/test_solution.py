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


def test_validation():
    fetch, _ = flaky({})
    with pytest.raises(TypeError):
        download_all("a", fetch, 1)
    with pytest.raises(TypeError):
        download_all(["a", 1], fetch, 1)
    with pytest.raises(TypeError):
        download_all(["a"], "fetch", 1)
    for workers in (0, -1, True, 1.0):
        with pytest.raises(ValueError):
            download_all(["a"], fetch, workers)
    for retries in (-1, True, 1.5):
        with pytest.raises(ValueError):
            download_all(["a"], fetch, 1, retries)


def test_zero_retries_returns_first_exception():
    fetch, counts = flaky({"a": 5})
    result = download_all(["a"], fetch, 1, retries=0)
    assert isinstance(result["a"], OSError) and str(result["a"]) == "a attempt 1"
    assert counts["a"] == 1


def test_concurrency_is_bounded_by_workers():
    active = []
    peak = [0]
    lock = threading.Lock()

    def fetch(url):
        with lock:
            active.append(url)
            peak[0] = max(peak[0], len(active))
        time.sleep(0.02)
        with lock:
            active.remove(url)
        return b"x"

    urls = [f"u{i}" for i in range(8)]
    download_all(urls, fetch, workers=3)
    assert peak[0] <= 3
    peak[0] = 0
    download_all(urls, fetch, workers=1)
    assert peak[0] == 1


def test_non_exception_base_exceptions_are_not_retried():
    def fetch(url):
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        download_all(["a"], fetch, 1)


def test_values_are_the_bytes_returned_by_fetch():
    payload = bytes(range(256))
    result = download_all(["p"], lambda url: payload, 2)
    assert result["p"] is payload


def test_default_retries_is_two():
    fetch, counts = flaky({"a": 3})
    result = download_all(["a"], fetch, 1)
    assert isinstance(result["a"], OSError) and str(result["a"]) == "a attempt 3"
    assert counts["a"] == 3
