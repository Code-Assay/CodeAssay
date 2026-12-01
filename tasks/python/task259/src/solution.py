"""Async retry with exponential backoff, an optional cap and optional jitter."""

import asyncio
import dataclasses
from typing import Any


@dataclasses.dataclass
class RetryResult:
    value: Any
    attempts_used: int
    delays: list


async def retry_async(fn, attempts, base_delay, factor=2.0, max_delay=None,
                      jitter=None, retry_on=(Exception,), sleep=asyncio.sleep):
    if isinstance(attempts, bool) or not isinstance(attempts, int):
        raise TypeError("attempts must be an int")
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    if base_delay < 0:
        raise ValueError("base_delay must be >= 0")
    if factor < 1:
        raise ValueError("factor must be >= 1")
    delays = []
    raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
    for attempt in range(1, attempts + 1):  # keeps large attempt counts from overflowing
        try:
            value = await fn()
        except retry_on:
            if attempt == attempts:
                raise
            delay = raw
            if max_delay is not None:
                delay = min(delay, max_delay)
                raw = min(raw * factor, max_delay)
            else:
                raw = raw * factor
            if jitter is not None:
                delay = jitter(delay)
            delays.append(delay)
            await sleep(delay)
        else:
            return RetryResult(value, attempt, delays)
