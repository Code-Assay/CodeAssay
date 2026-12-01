# task314: Null Object Logger

## Description

Implement the null object pattern for logging. Class Logger is the base: info(self, msg: str) -> None, warn(self, msg: str) -> None, error(self, msg: str) -> None, and the property entries -> list[tuple[str, str]] all raise NotImplementedError. Class ListLogger(Logger) records each call as a (level, msg) tuple in call order, where level is 'info', 'warn', or 'error'; its entries property returns a new list each time, so changing the returned list does not change the logger. Class NullLogger(Logger) accepts every call, returns None, records nothing, and its entries property is always []. In both loggers a msg that is not a str raises TypeError and nothing is recorded. make_logger(enabled: bool) -> Logger returns a new ListLogger when enabled is true and a new NullLogger otherwise. Class Service(logger: Logger) stores the logger as the attribute logger and raises TypeError when logger is not a Logger instance, so Service(None) raises TypeError. Service.run(self, x: int) -> int calls self.logger.info('run ' + str(x)) and returns x * 2; the service never checks whether the logger is None. Example: make_logger(False).info('x') returns None and entries stays []; s = Service(make_logger(True)); s.run(3) == 6 and s.logger.entries == [('info', 'run 3')].

## Reference solution (src/solution.py)

```python
class Logger:
    """Base logger; every method is abstract."""

    def info(self, msg: str) -> None:
        raise NotImplementedError

    def warn(self, msg: str) -> None:
        raise NotImplementedError

    def error(self, msg: str) -> None:
        raise NotImplementedError

    @property
    def entries(self) -> list[tuple[str, str]]:
        raise NotImplementedError


def _check(msg: str) -> None:
    if not isinstance(msg, str):
        raise TypeError("msg must be str")


class ListLogger(Logger):
    def __init__(self) -> None:
        self._entries: list[tuple[str, str]] = []

    def _log(self, level: str, msg: str) -> None:
        _check(msg)
        self._entries.append((level, msg))

    def info(self, msg: str) -> None:
        self._log("info", msg)

    def warn(self, msg: str) -> None:
        self._log("warn", msg)

    def error(self, msg: str) -> None:
        self._log("error", msg)

    @property
    def entries(self) -> list[tuple[str, str]]:
        return list(self._entries)


class NullLogger(Logger):
    def info(self, msg: str) -> None:
        _check(msg)

    def warn(self, msg: str) -> None:
        _check(msg)

    def error(self, msg: str) -> None:
        _check(msg)

    @property
    def entries(self) -> list[tuple[str, str]]:
        return []


def make_logger(enabled: bool) -> Logger:
    return ListLogger() if enabled else NullLogger()


class Service:
    def __init__(self, logger: Logger) -> None:
        if not isinstance(logger, Logger):
            raise TypeError("logger must be a Logger")
        self.logger = logger

    def run(self, x: int) -> int:
        self.logger.info("run " + str(x))
        return x * 2
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import ListLogger, Logger, NullLogger, Service, make_logger


def test_worked_example():
    null = make_logger(False)
    assert null.info("x") is None
    assert null.entries == []
    s = Service(make_logger(True))
    assert s.run(3) == 6
    assert s.logger.entries == [("info", "run 3")]


def test_list_logger_records_levels_in_order():
    log = ListLogger()
    log.warn("w")
    log.info("i")
    log.error("e")
    assert log.entries == [("warn", "w"), ("info", "i"), ("error", "e")]


def test_null_logger_records_nothing_and_returns_none():
    log = NullLogger()
    assert log.info("a") is None
    assert log.warn("b") is None
    assert log.error("c") is None
    assert log.entries == []


def test_service_with_none_raises_type_error():
    with pytest.raises(TypeError):
        Service(None)


def test_base_logger_methods_raise_not_implemented():
    base = Logger()
    with pytest.raises(NotImplementedError):
        base.info("x")
    with pytest.raises(NotImplementedError):
        base.warn("x")
    with pytest.raises(NotImplementedError):
        base.error("x")
    with pytest.raises(NotImplementedError):
        base.entries


def test_null_logger_rejects_non_str_message():
    log = NullLogger()
    with pytest.raises(TypeError):
        log.info(5)
    with pytest.raises(TypeError):
        log.error(None)
    assert log.entries == []


def test_make_logger_picks_class_and_new_instances():
    assert isinstance(make_logger(True), ListLogger)
    assert isinstance(make_logger(False), NullLogger)
    assert make_logger(True) is not make_logger(True)
    assert isinstance(make_logger(True), Logger)
    assert isinstance(make_logger(False), Logger)


def test_entries_returns_a_copy():
    log = ListLogger()
    log.info("a")
    snapshot = log.entries
    snapshot.append(("info", "b"))
    snapshot.clear()
    assert log.entries == [("info", "a")]


def test_list_logger_rejects_non_str_and_records_nothing():
    log = ListLogger()
    log.info("ok")
    with pytest.raises(TypeError):
        log.warn(3)
    with pytest.raises(TypeError):
        log.info(["x"])
    assert log.entries == [("info", "ok")]


def test_service_run_values_and_messages():
    s = Service(ListLogger())
    assert s.run(0) == 0
    assert s.run(-2) == -4
    assert s.run(10) == 20
    assert s.logger.entries == [("info", "run 0"), ("info", "run -2"), ("info", "run 10")]


def test_service_rejects_non_logger_object():
    class Fake:
        def info(self, msg):
            return None

    with pytest.raises(TypeError):
        Service(Fake())
    with pytest.raises(TypeError):
        Service("logger")


def test_fresh_list_logger_is_empty_and_service_with_null_logger_stays_empty():
    assert ListLogger().entries == []
    s = Service(NullLogger())
    assert s.run(7) == 14
    assert s.logger.entries == []
```
