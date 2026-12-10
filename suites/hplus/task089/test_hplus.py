from unittest.mock import patch

import pytest
from src.solution import retry


def test_rule02_other_exception_is_not_retried():
    """Rule 2: on exceptions"""
    calls = []

    def fn():
        calls.append(1)
        raise KeyError("missing")

    with patch("time.sleep"), pytest.raises(KeyError):
        retry(fn, 4, 0.0, (ValueError, OSError))
    assert len(calls) == 1

    calls2 = []

    def fn2():
        calls2.append(1)
        raise RuntimeError("boom")

    with patch("time.sleep"), pytest.raises(RuntimeError):
        retry(fn2, 2, 0.0, (ZeroDivisionError,))
    assert len(calls2) == 1


def test_rule04_raises_the_exception_of_the_last_attempt():
    """Rule 4: raises last exception"""
    raised = []

    def fn():
        exc = OSError(f"try {len(raised) + 1}")
        raised.append(exc)
        raise exc

    with patch("time.sleep"), pytest.raises(OSError) as excinfo:
        retry(fn, 4, 0.0, (OSError,))
    assert excinfo.value is raised[-1]

    kinds = [ValueError("first"), KeyError("second")]
    pending = list(kinds)

    def fn2():
        raise pending.pop(0)

    with patch("time.sleep"), pytest.raises(KeyError):
        retry(fn2, 2, 0.0, (ValueError, KeyError))


def test_rule07_worked_example():
    """Rule 7: Example: retry(flaky_fn, 3, 0.1, (IOError,)) -> result or raises"""
    calls = []

    def flaky_fn():
        calls.append(1)
        if len(calls) < 3:
            raise IOError("not yet")
        return "payload"

    with patch("time.sleep"):
        assert retry(flaky_fn, 3, 0.1, (IOError,)) == "payload"

    def failing_fn():
        raise IOError("never")

    with patch("time.sleep"), pytest.raises(IOError):
        retry(failing_fn, 3, 0.1, (IOError,))
