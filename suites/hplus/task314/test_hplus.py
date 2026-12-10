from src.solution import ListLogger


def test_rule03_entries_follow_the_order_of_the_calls():
    """Rule 3: in call order"""
    log = ListLogger()
    for msg in ("zeta", "alpha", "mid", "alpha"):
        log.info(msg)
    assert log.entries == [("info", "zeta"), ("info", "alpha"), ("info", "mid"), ("info", "alpha")]
    log.info("beta")
    assert log.entries[-1] == ("info", "beta")


def test_rule05_warn_is_recorded_with_the_level_warn():
    """Rule 5: where level is [...] 'warn'"""
    log = ListLogger()
    log.warn("disk almost full")
    assert log.entries == [("warn", "disk almost full")]


def test_rule06_error_is_recorded_with_the_level_error():
    """Rule 6: where level is [...] or 'error'"""
    log = ListLogger()
    log.error("write failed")
    assert log.entries == [("error", "write failed")]


def test_rule07_changes_of_a_returned_list_do_not_reach_the_logger():
    """Rule 7: its entries property returns a new list each time, so changing the returned list does not change the logger"""
    log = ListLogger()
    log.info("one")
    log.info("two")
    before = list(log.entries)
    got = log.entries
    got.reverse()
    got.pop()
    got.insert(0, ("info", "made up"))
    assert log.entries == before
    assert log.entries is not log.entries
