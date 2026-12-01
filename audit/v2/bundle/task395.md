# task395: Bounded Parallel Downloader Simulator

## Description

Implement download_all(urls: list[str], fetch: Callable[[str], bytes], workers: int, retries: int = 2) -> dict[str, bytes | Exception]. urls must be a list of str (TypeError otherwise); workers must be an int >= 1 and retries an int >= 0, both with bool excluded (ValueError otherwise); fetch must be callable (TypeError). Distinct urls are fetched with a concurrent.futures.ThreadPoolExecutor created with max_workers=workers and used as a context manager, one job per distinct url in first-seen order, so at most workers fetches run at the same time. A job calls fetch(url); when fetch raises an Exception the job calls it again, up to retries more times, and stops at the first success; when every attempt failed the last exception instance is the job's result. The function returns a dict whose keys are the distinct urls in first-seen order and whose values are the bytes returned by fetch or the final exception; a duplicate url in the input is fetched once and appears once. An empty list returns {}. Example: with fetch returning b'ok' for 'a' and raising OSError twice then returning b'late' for 'b', download_all(['a', 'b', 'a'], fetch, workers=2) == {'a': b'ok', 'b': b'late'} and fetch was called three times for 'b'; with retries=1 the result for 'b' is the second OSError instance.

## Reference solution (src/solution.py)

```python
from concurrent.futures import ThreadPoolExecutor


def _job(url: str, fetch, retries: int):
    last = None
    for _ in range(retries + 1):
        try:
            return fetch(url)
        except Exception as exc:  # noqa: BLE001 - the last failure is the result
            last = exc
    return last


def download_all(urls: list, fetch, workers: int, retries: int = 2) -> dict:
    if not isinstance(urls, list) or any(not isinstance(u, str) for u in urls):
        raise TypeError("urls must be a list of str")
    if not callable(fetch):
        raise TypeError("fetch must be callable")
    if isinstance(workers, bool) or not isinstance(workers, int) or workers < 1:
        raise ValueError("workers must be an int >= 1")
    if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
        raise ValueError("retries must be an int >= 0")
    distinct = list(dict.fromkeys(urls))
    if not distinct:
        return {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_job, url, fetch, retries) for url in distinct]
        return {url: future.result() for url, future in zip(distinct, futures)}
```

## Full test suite (tests/test_solution.py)

```python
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


def test_empty_and_order_of_keys():
    fetch, _ = flaky({})
    assert download_all([], fetch, 3) == {}
    result = download_all(["z", "y", "z", "x", "y"], fetch, 1)
    assert list(result) == ["z", "y", "x"]


def test_zero_retries_returns_first_exception():
    fetch, counts = flaky({"a": 5})
    result = download_all(["a"], fetch, 1, retries=0)
    assert isinstance(result["a"], OSError) and str(result["a"]) == "a attempt 1"
    assert counts["a"] == 1


def test_retry_stops_at_first_success():
    fetch, counts = flaky({"a": 1})
    result = download_all(["a"], fetch, 1, retries=5)
    assert result["a"] == b"data-a"
    assert counts["a"] == 2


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


def test_workers_actually_run_in_parallel():
    barrier = threading.Barrier(3, timeout=2)

    def fetch(url):
        barrier.wait()
        return url.encode()

    result = download_all(["a", "b", "c"], fetch, workers=3)
    assert result == {"a": b"a", "b": b"b", "c": b"c"}


def test_non_exception_base_exceptions_are_not_retried():
    def fetch(url):
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        download_all(["a"], fetch, 1)


def test_each_url_keeps_its_own_retry_budget():
    fetch, counts = flaky({"a": 2, "b": 3, "c": 0})
    result = download_all(["a", "b", "c"], fetch, 2, retries=2)
    assert result["a"] == b"data-a"
    assert isinstance(result["b"], OSError)
    assert result["c"] == b"data-c"
    assert counts == {"a": 3, "b": 3, "c": 1}


def test_values_are_the_bytes_returned_by_fetch():
    payload = bytes(range(256))
    result = download_all(["p"], lambda url: payload, 2)
    assert result["p"] is payload


def test_exception_types_other_than_oserror_are_retried_too():
    calls = []

    def fetch(url):
        calls.append(url)
        if len(calls) < 3:
            raise ValueError("no")
        return b"ok"

    assert download_all(["v"], fetch, 1, retries=2) == {"v": b"ok"}
    assert len(calls) == 3


def test_default_retries_is_two():
    fetch, counts = flaky({"a": 3})
    result = download_all(["a"], fetch, 1)
    assert isinstance(result["a"], OSError) and str(result["a"]) == "a attempt 3"
    assert counts["a"] == 3
```
