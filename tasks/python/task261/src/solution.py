"""Priority scheduler that runs submitted tasks on worker threads."""

import heapq
import threading


def _check_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s must be an int" % name)


class PriorityScheduler:
    def __init__(self):
        self._lock = threading.Lock()
        self._heap = []
        self._next_id = 1
        self._started = False

    def submit(self, priority, fn, *args):
        _check_int(priority, "priority")
        with self._lock:
            if self._started:
                raise RuntimeError("scheduler already started")
            task_id = self._next_id
            self._next_id += 1
            heapq.heappush(self._heap, (priority, task_id, fn, args))
            return task_id

    def cancel(self, task_id):
        with self._lock:
            for index, entry in enumerate(self._heap):
                if entry[1] == task_id:
                    del self._heap[index]
                    heapq.heapify(self._heap)
                    return True
            return False

    def _take(self):
        priority, task_id, fn, args = heapq.heappop(self._heap)
        return task_id, fn, args

    def pending(self):
        with self._lock:
            return [(priority, task_id) for priority, task_id, _, _ in sorted(self._heap)]

    def run(self, workers=1):
        _check_int(workers, "workers")
        if workers < 1:
            raise ValueError("workers must be >= 1")
        with self._lock:
            if self._started:
                raise RuntimeError("scheduler already started")
            self._started = True
        results = {}

        def worker():
            while True:
                with self._lock:
                    if not self._heap:
                        return
                    task_id, fn, args = self._take()
                try:
                    outcome = fn(*args)
                except Exception as exc:
                    outcome = exc
                with self._lock:
                    results[task_id] = outcome

        threads = [threading.Thread(target=worker) for _ in range(workers)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        return results
