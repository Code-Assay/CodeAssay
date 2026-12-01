"""Throttle and debounce decorators driven by an injected clock."""

import functools
import threading


def throttle(seconds, clock):
    if seconds < 0:
        raise ValueError("seconds must be >= 0")

    def decorator(fn):
        lock = threading.Lock()
        state = {"last": None, "result": None}

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            with lock:
                now = clock()
                if state["last"] is None or now - state["last"] >= seconds:
                    state["last"] = now
                    wrapper.call_count += 1
                    state["result"] = fn(*args, **kwargs)
                return state["result"]

        wrapper.call_count = 0
        return wrapper

    return decorator


def debounce(seconds, clock):
    if seconds < 0:
        raise ValueError("seconds must be >= 0")

    def decorator(fn):
        lock = threading.Lock()
        state = {"pending": None}

        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            with lock:
                state["pending"] = (args, kwargs, clock())
            return None

        def flush():
            with lock:
                if state["pending"] is None:
                    return None
                args, kwargs, stamp = state["pending"]
                if clock() - stamp < seconds:
                    return None
                state["pending"] = None
                wrapper.call_count += 1
                return fn(*args, **kwargs)

        wrapper.call_count = 0
        wrapper.flush = flush
        wrapper.pending = lambda: state["pending"] is not None
        return wrapper

    return decorator
