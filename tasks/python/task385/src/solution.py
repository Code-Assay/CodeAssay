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
