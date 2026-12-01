import asyncio
from typing import Any, AsyncIterable, Awaitable, Callable

_DONE = object()


async def _read(source: AsyncIterable[Any], out: asyncio.Queue) -> None:
    async for item in source:
        await out.put(item)
    await out.put(_DONE)


async def _work(stage: Callable[[Any], Awaitable[Any]], inp: asyncio.Queue, out: asyncio.Queue) -> None:
    while True:
        item = await inp.get()
        if item is _DONE:
            await out.put(_DONE)
            return
        await out.put(await stage(item))


async def _collect(inp: asyncio.Queue, results: list) -> None:
    while True:
        item = await inp.get()
        if item is _DONE:
            return
        results.append(item)


async def run_pipeline(
    source: AsyncIterable[Any],
    stages: list[Callable[[Any], Awaitable[Any]]],
    buffer: int,
) -> list:
    if isinstance(buffer, bool) or not isinstance(buffer, int) or buffer <= 0:
        raise ValueError("buffer must be a positive int")
    stages = list(stages)
    for stage in stages:
        if not callable(stage):
            raise TypeError("every stage must be callable")
    if not stages:
        return [item async for item in source]
    queues = [asyncio.Queue(maxsize=buffer) for _ in range(len(stages) + 1)]
    results: list = []
    tasks = [asyncio.create_task(_read(source, queues[0]))]
    for index, stage in enumerate(stages):
        tasks.append(asyncio.create_task(_work(stage, queues[index], queues[index + 1])))
    tasks.append(asyncio.create_task(_collect(queues[-1], results)))
    try:
        await asyncio.gather(*tasks)
    except BaseException:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise
    return results
