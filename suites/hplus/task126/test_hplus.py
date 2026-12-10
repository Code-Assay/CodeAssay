from src.solution import HighHandler, LowHandler, MidHandler


def test_rule02_low_handler_limit_of_100_is_exclusive():
    """Rule 2: LowHandler (amount < 100 -> 'low')"""
    assert LowHandler().handle(99) == "low"
    assert LowHandler().handle(100) is None


def test_rule03_mid_handler_takes_100_and_stops_before_1000():
    """Rule 3: MidHandler (100 <= amount < 1000 -> 'mid')"""
    assert MidHandler().handle(100) == "mid"
    assert MidHandler().handle(999) == "mid"
    assert MidHandler().handle(99) is None
    assert MidHandler().handle(1000) is None


def test_rule04_high_handler_takes_1000():
    """Rule 4: HighHandler (amount >= 1000 -> 'high')"""
    assert HighHandler().handle(1000) == "high"
    assert HighHandler().handle(1001) == "high"
    assert HighHandler().handle(999) is None
