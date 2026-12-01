"""Run awaitables with a concurrency limit, keeping input order."""

import asyncio


def _close(aw):
    if hasattr(aw, "close"):
        aw.close()


async def gather_limited(coros, limit, cancel_on_error=True):
    if limit < 1:
        raise ValueError("limit must be >= 1")
    coros = list(coros)
    if not coros:
        return []
    sem = asyncio.Semaphore(limit)
    failed = False

    async def run(aw):
        nonlocal failed
        try:
            async with sem:
                if failed:
                    _close(aw)
                    return None
                return await aw
        except asyncio.CancelledError:
            _close(aw)
            raise
        except Exception:
            if cancel_on_error:
                failed = True
            raise

    tasks = [asyncio.ensure_future(run(aw)) for aw in coros]
    if not cancel_on_error:
        return await asyncio.gather(*tasks, return_exceptions=True)
    try:
        return await asyncio.gather(*tasks)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
