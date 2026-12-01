import pytest

from src.solution import ListLogger, Logger, NullLogger, Service, make_logger


def test_list_logger_records_levels_in_order():
    log = ListLogger()
    log.warn("w")
    log.info("i")
    log.error("e")
    assert log.entries == [("warn", "w"), ("info", "i"), ("error", "e")]


def test_service_with_none_raises_type_error():
    with pytest.raises(TypeError):
        Service(None)


def test_null_logger_rejects_non_str_message():
    log = NullLogger()
    with pytest.raises(TypeError):
        log.info(5)
    with pytest.raises(TypeError):
        log.error(None)
    assert log.entries == []


def test_entries_returns_a_copy():
    log = ListLogger()
    log.info("a")
    snapshot = log.entries
    snapshot.append(("info", "b"))
    snapshot.clear()
    assert log.entries == [("info", "a")]


def test_service_run_values_and_messages():
    s = Service(ListLogger())
    assert s.run(0) == 0
    assert s.run(-2) == -4
    assert s.run(10) == 20
    assert s.logger.entries == [("info", "run 0"), ("info", "run -2"), ("info", "run 10")]


def test_fresh_list_logger_is_empty_and_service_with_null_logger_stays_empty():
    assert ListLogger().entries == []
    s = Service(NullLogger())
    assert s.run(7) == 14
    assert s.logger.entries == []
