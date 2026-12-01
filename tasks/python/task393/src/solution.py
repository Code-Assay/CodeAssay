import threading


class Worker:
    def __init__(self, target, name=None):
        if not callable(target):
            raise TypeError("target must be callable")
        self._target = target
        self._name = name
        self._thread = None
        self._event = None
        self._result = None
        self._exception = None
        self._lock = threading.Lock()

    def _run(self) -> None:
        try:
            value = self._target(self._event)
        except BaseException as exc:  # noqa: BLE001 - captured for the caller
            self._exception = exc
        else:
            self._result = value

    def start(self) -> None:
        with self._lock:
            if self._thread is not None:
                raise RuntimeError("worker already started")
            self._event = threading.Event()
            self._thread = threading.Thread(target=self._run, name=self._name, daemon=True)
            self._thread.start()

    def stop(self, timeout=None) -> bool:
        if timeout is not None and timeout < 0:
            raise ValueError("timeout must be >= 0")
        if self._thread is None:
            return True
        self._event.set()
        self._thread.join(timeout)
        return not self._thread.is_alive()

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    @property
    def result(self):
        return self._result

    @property
    def exception(self):
        return self._exception

    @property
    def stop_event(self):
        return self._event

    def raise_if_failed(self) -> None:
        if self._exception is not None:
            raise self._exception
