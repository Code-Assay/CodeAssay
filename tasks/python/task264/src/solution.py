"""Atomic reference with compare-and-set, and a CAS-based stack built on it."""

import threading


class AtomicReference:
    def __init__(self, value):
        self._value = value
        self._retries = 0
        self._lock = threading.Lock()

    def get(self):
        with self._lock:
            return self._value

    def set(self, value):
        with self._lock:
            self._value = value

    def compare_and_set(self, expected, new):
        with self._lock:
            if self._value is expected:
                self._value = new
                return True
            return False

    def get_and_set(self, new):
        with self._lock:
            old = self._value
            self._value = new
            return old

    def update(self, fn):
        while True:
            current = self.get()
            new = fn(current)
            if self.compare_and_set(current, new):
                return new
            with self._lock:
                self._retries += 1

    @property
    def retries(self):
        with self._lock:
            return self._retries


class LockFreeStack:
    def __init__(self):
        self._ref = AtomicReference(())

    def push(self, item):
        while True:
            current = self._ref.get()
            if self._ref.compare_and_set(current, (item,) + current):
                return

    def pop(self):
        while True:
            current = self._ref.get()
            if not current:
                raise IndexError("pop from empty stack")
            if self._ref.compare_and_set(current, current[1:]):
                return current[0]

    def __len__(self):
        return len(self._ref.get())
