from src.solution import TokenBucket


def test_rule06_refused_allow_consumes_nothing():
    """Rule 6: and consumes nothing"""
    b = TokenBucket(5)
    b.allow(4)
    b.allow(3)
    assert b.tokens == 1
    assert b.allow(1) is True

    c = TokenBucket(4)
    c.allow(6)
    assert c.tokens == 4


def test_rule08_refill_adds_n_tokens():
    """Rule 8: refill(n) adds n tokens"""
    b = TokenBucket(6)
    b.allow(5)
    b.refill(3)
    assert b.tokens == 4

    c = TokenBucket(10)
    c.allow(10)
    c.refill(2)
    c.refill(3)
    assert c.tokens == 5
    assert c.allow(5) is True


def test_rule09_refill_is_capped_at_capacity():
    """Rule 9: capped at capacity"""
    b = TokenBucket(4)
    b.allow(1)
    b.refill(10)
    assert b.tokens == 4

    c = TokenBucket(3)
    c.refill(1)
    assert c.tokens == 3
    assert c.allow(3) is True
    assert c.allow(1) is False


def test_rule11_tokens_property_is_read_only():
    """Rule 11: read-only"""
    b = TokenBucket(3)
    try:
        b.tokens = 0
    except Exception:
        pass
    assert b.tokens == 3

    b.allow()
    try:
        b.tokens = 3
    except Exception:
        pass
    assert b.tokens == 2


def test_rule12_worked_example():
    """Rule 12: Example: b=TokenBucket(2); b.allow() -> True; b.allow() -> True; b.allow() -> False; b.refill(1); b.allow() -> True; b.tokens -> 0"""
    b = TokenBucket(2)
    assert b.allow() is True
    assert b.allow() is True
    assert b.allow() is False
    b.refill(1)
    assert b.allow() is True
    assert b.tokens == 0
