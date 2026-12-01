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
