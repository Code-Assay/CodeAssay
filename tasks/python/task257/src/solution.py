"""Multi-stage thread pool pipeline that preserves input order."""

from concurrent.futures import ThreadPoolExecutor


class PipelineError(RuntimeError):
    def __init__(self, stage_index, item_index, cause):
        super().__init__(
            "stage %d failed on item %d: %r" % (stage_index, item_index, cause)
        )
        self.stage_index = stage_index
        self.item_index = item_index
        self.cause = cause


def _run_stage(stage, items, workers, stage_index):
    if workers < 1:
        raise ValueError("workers must be >= 1")
    if not callable(stage):
        raise TypeError("stage must be callable")
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(stage, item) for item in items]
    results = []
    for index, future in enumerate(futures):
        exc = future.exception()
        if exc is not None:
            raise PipelineError(stage_index, index, exc)
        results.append(future.result())
    return results


def map_stage(stage, items, workers):
    return _run_stage(stage, list(items), workers, 0)


class Pipeline:
    def __init__(self, stages, workers=4):
        if workers < 1:
            raise ValueError("workers must be >= 1")
        stages = list(stages)
        for stage in stages:
            if not callable(stage):
                raise TypeError("every stage must be callable")
        self.stages = stages
        self.workers = workers

    def run(self, items):
        current = list(items)
        for stage_index, stage in enumerate(self.stages):
            current = _run_stage(stage, current, self.workers, stage_index)
        return current
