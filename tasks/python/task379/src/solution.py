from datetime import timezone
from email.utils import parsedate_to_datetime

_RETRYABLE = {429, 502, 503}
_USES_HEADER = {429, 503}


def parse_retry_after(value: str, now: int) -> int:
    if not isinstance(value, str) or value == "" or value != value.strip():
        raise ValueError("Retry-After must be a non-empty string without surrounding whitespace")
    if value.isascii() and value.isdigit():
        return int(value)
    try:
        moment = parsedate_to_datetime(value)
    except (TypeError, ValueError, IndexError) as exc:
        raise ValueError(f"invalid Retry-After value: {value!r}") from exc
    if moment is None:
        raise ValueError(f"invalid Retry-After value: {value!r}")
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return max(0, int(moment.timestamp()) - now)


def backoff_schedule(
    status: int,
    retry_after: str | None,
    attempt: int,
    now: int,
    base: float = 1.0,
    cap: float = 60.0,
) -> float | None:
    if isinstance(attempt, bool) or not isinstance(attempt, int):
        raise TypeError("attempt must be an int")
    if attempt < 1:
        raise ValueError("attempt must be at least 1")
    if status not in _RETRYABLE:
        return None
    if status in _USES_HEADER and retry_after is not None:
        return float(parse_retry_after(retry_after, now))
    try:
        grown = base * 2.0 ** (attempt - 1)
    except OverflowError:
        grown = float("inf")
    return float(min(cap, grown))
