import pytest

from src.solution import CurrencyMismatch, Money


def test_rule01_currency_mismatch_is_a_value_error():
    """Rule 1: class CurrencyMismatch(ValueError)"""
    assert issubclass(CurrencyMismatch, ValueError)
    with pytest.raises(ValueError):
        Money(3, "GBP") + Money(4, "JPY")


def test_rule02_amount_that_is_not_an_int_raises_type_error():
    """Rule 2: amount must be int [...] (TypeError)"""
    with pytest.raises(TypeError):
        Money(12.5, "USD")
    with pytest.raises(TypeError):
        Money("250", "GBP")
    with pytest.raises(TypeError):
        Money(None, "USD")


def test_rule03_bool_amount_raises_type_error():
    """Rule 3: and not bool"""
    with pytest.raises(TypeError):
        Money(False, "USD")
    with pytest.raises(TypeError):
        Money(True, "GBP")


def test_rule04_currency_that_is_not_a_str_raises_type_error():
    """Rule 4: currency must be str (TypeError)"""
    with pytest.raises(TypeError):
        Money(100, None)
    with pytest.raises(TypeError):
        Money(100, b"USD")
    with pytest.raises(TypeError):
        Money(100, ("U", "S", "D"))


def test_rule05_currency_of_another_length_raises_value_error():
    """Rule 5: of exactly three"""
    for bad in ("GB", "DOLLAR", "X", "USDX"):
        with pytest.raises(ValueError):
            Money(1, bad)


def test_rule06_currency_with_lowercase_letters_raises_value_error():
    """Rule 6: uppercase"""
    for bad in ("usd", "Gbp", "jpY"):
        with pytest.raises(ValueError):
            Money(1, bad)


def test_rule07_currency_with_non_ascii_uppercase_letters_raises_value_error():
    """Rule 7: ASCII letters A to Z"""
    for bad in ("ÄBC", "ΑΒΓ", "ÉUR"):
        with pytest.raises(ValueError):
            Money(1, bad)


def test_rule08_currency_with_trailing_newline_raises_value_error():
    """Rule 8: and nothing else, so a trailing newline is invalid (ValueError)"""
    for bad in ("USD\n", "GBP\n"):
        with pytest.raises(ValueError):
            Money(1, bad)


def test_rule10_deleting_an_attribute_raises_attribute_error():
    """Rule 10: or deleting any attribute raises AttributeError"""
    m = Money(730, "JPY")
    with pytest.raises(AttributeError):
        del m.currency
    with pytest.raises(AttributeError):
        del m.amount


def test_rule13_add_and_subtract_with_the_same_currency():
    """Rule 13: + and - between two Money values with the same currency return a new Money"""
    total = Money(320, "USD") + Money(45, "USD")
    assert isinstance(total, Money)
    assert total == Money(365, "USD")
    difference = Money(320, "USD") - Money(45, "USD")
    assert isinstance(difference, Money)
    assert difference == Money(275, "USD")
    assert Money(-10, "GBP") + Money(4, "GBP") == Money(-6, "GBP")
    assert Money(-10, "GBP") - Money(4, "GBP") == Money(-14, "GBP")


def test_rule14_add_and_subtract_with_different_currencies():
    """Rule 14: different currencies raise CurrencyMismatch"""
    with pytest.raises(CurrencyMismatch):
        Money(5, "GBP") + Money(5, "JPY")
    with pytest.raises(CurrencyMismatch):
        Money(5, "CHF") - Money(1, "SEK")


def test_rule20_product_is_rounded_from_the_decimal_text_of_the_factor():
    """Rule 20: (decimal ROUND_HALF_EVEN applied to Decimal(amount) * Decimal(str(factor)))"""
    assert Money(300, "USD") * 1.005 == Money(302, "USD")
    assert Money(50, "GBP") * 1.09 == Money(54, "GBP")
    assert Money(700, "USD") * 0.035 == Money(24, "USD")


def test_rule22_comparison_with_different_currencies():
    """Rule 22: and raise CurrencyMismatch otherwise"""
    with pytest.raises(CurrencyMismatch):
        Money(3, "GBP") < Money(4, "JPY")
    with pytest.raises(CurrencyMismatch):
        Money(3, "GBP") <= Money(4, "JPY")
    with pytest.raises(CurrencyMismatch):
        Money(9, "CHF") > Money(4, "SEK")
    with pytest.raises(CurrencyMismatch):
        Money(9, "CHF") >= Money(9, "SEK")


def test_rule26_bool_ratio_raises_type_error():
    """Rule 26: (bool raises TypeError)"""
    money = Money(90, "USD")
    with pytest.raises(TypeError):
        money.allocate([1, False])
    with pytest.raises(TypeError):
        money.allocate([2, True, 3])


def test_rule28_ratios_with_sum_zero_raise_value_error():
    """Rule 28: with a sum > 0, else ValueError"""
    money = Money(90, "USD")
    with pytest.raises(ValueError):
        money.allocate([0])
    with pytest.raises(ValueError):
        money.allocate([0, 0, 0])


def test_rule32_from_decimal_text_that_is_not_a_number():
    """Rule 32: or text that is not a decimal number raises ValueError"""
    for bad in ("twelve", "1.2.3", "4x"):
        with pytest.raises(ValueError):
            Money.from_decimal(bad, "USD")


def test_rule36_repr():
    """Rule 36: repr gives Money(1234, 'EUR')"""
    assert repr(Money(1234, "EUR")) == "Money(1234, 'EUR')"
    assert repr(Money(905, "CHF")) == "Money(905, 'CHF')"
    assert repr(Money(-75, "USD")) == "Money(-75, 'USD')"
