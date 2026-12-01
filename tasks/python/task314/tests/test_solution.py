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
