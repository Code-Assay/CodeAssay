import pytest

from src.solution import ListLogger, Logger, NullLogger, Service, make_logger


def test_worked_example():
    null = make_logger(False)
    assert null.info("x") is None
    assert null.entries == []
    s = Service(make_logger(True))
    assert s.run(3) == 6
    assert s.logger.entries == [("info", "run 3")]


def test_null_logger_records_nothing_and_returns_none():
    log = NullLogger()
    assert log.info("a") is None
    assert log.warn("b") is None
    assert log.error("c") is None
    assert log.entries == []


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


def test_make_logger_picks_class_and_new_instances():
    assert isinstance(make_logger(True), ListLogger)
    assert isinstance(make_logger(False), NullLogger)
    assert make_logger(True) is not make_logger(True)
    assert isinstance(make_logger(True), Logger)
    assert isinstance(make_logger(False), Logger)


def test_list_logger_rejects_non_str_and_records_nothing():
    log = ListLogger()
    log.info("ok")
    with pytest.raises(TypeError):
        log.warn(3)
    with pytest.raises(TypeError):
        log.info(["x"])
    assert log.entries == [("info", "ok")]


def test_service_rejects_non_logger_object():
    class Fake:
        def info(self, msg):
            return None

    with pytest.raises(TypeError):
        Service(Fake())
    with pytest.raises(TypeError):
        Service("logger")
