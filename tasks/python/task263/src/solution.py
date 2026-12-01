"""Thread-safe observable value with synchronous watchers and condition-based waiting."""

import threading


class Observable:
    def __init__(self, initial):
        self._value = initial
        self._version = 0
        self._cond = threading.Condition(threading.RLock())
        self._watchers = []

    def get(self):
        with self._cond:
            return self._value

    @property
    def version(self):
        with self._cond:
            return self._version

    def watch(self, callback):
        token = object()
        with self._cond:
            self._watchers.append((token, callback))

        def unsubscribe():
            with self._cond:
                self._watchers = [
                    entry for entry in self._watchers if entry[0] is not token
                ]

        return unsubscribe

    def set(self, value):
        with self._cond:
            old = self._value
            if value == old:
                return
            self._value = value
            self._version += 1
            self._cond.notify_all()
            first_error = None
            for _, callback in list(self._watchers):
                try:
                    callback(old, value)
                except Exception as exc:
                    if first_error is None:
                        first_error = exc
            if first_error is not None:
                raise first_error

    def wait_for(self, predicate, timeout=None):
        with self._cond:
            return bool(self._cond.wait_for(lambda: predicate(self._value), timeout))
