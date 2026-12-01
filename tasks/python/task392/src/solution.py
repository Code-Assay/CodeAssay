import asyncio
import math
from typing import Any, AsyncIterable


async def gather_events(
    sources: list[AsyncIterable[Any]],
    timeout: float,
    limit: int | None = None,
) -> list:
    if (isinstance(timeout, bool) or not isinstance(timeout, (int, float))
            or not math.isfinite(timeout) or timeout <= 0):
        raise ValueError("timeout must be a finite positive number")
    if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0):
        raise ValueError("limit must be None or a positive int")
    sources = list(sources)
    for source in sources:
        if not hasattr(source, "__aiter__"):
            raise TypeError("every source must be an async iterable")
    results: list = []
    tasks: list[asyncio.Task] = []
    errors: list[BaseException] = []

    def cancel_others() -> None:
        current = asyncio.current_task()
        for task in tasks:
            if task is not current:
                task.cancel()

    async def consume(source: AsyncIterable[Any]) -> None:
        iterator = source.__aiter__()
        try:
            while True:
                try:
                    item = await iterator.__anext__()
                except StopAsyncIteration:
                    return
                results.append(item)
                if limit is not None and len(results) >= limit:
                    cancel_others()
                    return
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            errors.append(exc)
            cancel_others()
        finally:
            aclose = getattr(iterator, "aclose", None)
            if aclose is not None:
                await aclose()

    tasks.extend(asyncio.create_task(consume(source)) for source in sources)
    try:
        await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), timeout)
    except asyncio.TimeoutError:
        pass
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
    if errors:
        raise errors[0]
    return results
