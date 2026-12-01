import math
from typing import Any, Callable


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


class Scheduler:
    def __init__(self, clock: Callable[[], float]) -> None:
        self._clock = clock
        self._jobs: dict[int, list] = {}
        self._next_id = 1
        self.errors: list[tuple[int, Exception]] = []

    def _add(self, due: float, interval: float | None, fn: Callable[[], Any]) -> int:
        if not callable(fn):
            raise TypeError("fn must be callable")
        job_id = self._next_id
        self._next_id += 1
        self._jobs[job_id] = [due, interval, fn]
        return job_id

    def every(self, interval: float, fn: Callable[[], Any]) -> int:
        if not _is_number(interval) or interval <= 0:
            raise ValueError("interval must be a positive number")
        return self._add(self._clock() + interval, interval, fn)

    def once(self, delay: float, fn: Callable[[], Any]) -> int:
        if not _is_number(delay) or delay < 0:
            raise ValueError("delay must be a non-negative number")
        return self._add(self._clock() + delay, None, fn)

    def cancel(self, job_id: int) -> bool:
        return self._jobs.pop(job_id, None) is not None

    def run_pending(self) -> list[int]:
        now = self._clock()
        due_ids = sorted(
            (job_id for job_id, job in self._jobs.items() if job[0] <= now),
            key=lambda job_id: (self._jobs[job_id][0], job_id),
        )
        executed = []
        for job_id in due_ids:
            job = self._jobs.get(job_id)
            if job is None:  # cancelled by an earlier job of this same call
                continue
            executed.append(job_id)
            try:
                job[2]()
            except Exception as exc:
                self._jobs.pop(job_id, None)
                self.errors.append((job_id, exc))
                continue
            if job[1] is None:
                self._jobs.pop(job_id, None)
            else:
                job[0] += job[1]
        return executed

    def next_run_at(self) -> float | None:
        if not self._jobs:
            return None
        return min(job[0] for job in self._jobs.values())
