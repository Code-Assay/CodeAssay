"""Single-flight deduplication of concurrent calls that share a key."""

import threading


class _Call:
    def __init__(self):
        self.done = threading.Event()
        self.result = None
        self.error = None


class SingleFlight:
    def __init__(self):
        self._lock = threading.Lock()
        self._calls = {}
        self._n_calls = 0
        self._n_shared = 0

    def do(self, key, fn):
        with self._lock:
            call = self._calls.get(key)
            leader = call is None
            if leader:
                call = _Call()
                self._calls[key] = call
                self._n_calls += 1
            else:
                self._n_shared += 1
        if leader:
            try:
                call.result = fn()
            except BaseException as exc:
                call.error = exc
            finally:
                with self._lock:
                    if self._calls.get(key) is call:
                        del self._calls[key]
                call.done.set()
        else:
            call.done.wait()
        if call.error is not None:
            raise call.error
        return call.result

    @property
    def in_flight(self):
        with self._lock:
            return set(self._calls)

    @property
    def stats(self):
        with self._lock:
            return {"calls": self._n_calls, "shared": self._n_shared}

    def forget(self, key):
        with self._lock:
            self._calls.pop(key, None)
