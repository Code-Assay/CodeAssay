import pytest

from src.solution import CurrencyMismatch, Money


def eur(amount):
    return Money(amount, "EUR")


def test_add_sub_and_str():
    total = eur(1050) + eur(199)
    assert total == eur(1249)
    assert str(total) == "12.49 EUR"
    assert eur(100) - eur(250) == eur(-150)
    assert str(eur(100) - eur(250)) == "-1.50 EUR"
    assert repr(eur(1234)) == "Money(1234, 'EUR')"


def test_currency_mismatch_on_arithmetic_and_comparison():
    assert issubclass(CurrencyMismatch, ValueError)
    with pytest.raises(CurrencyMismatch):
        eur(1) + Money(1, "USD")
    with pytest.raises(CurrencyMismatch):
        eur(1) - Money(1, "USD")
    with pytest.raises(CurrencyMismatch):
        eur(1) < Money(2, "USD")
    with pytest.raises(CurrencyMismatch):
        eur(1) >= Money(2, "USD")


def test_amount_type_errors():
    with pytest.raises(TypeError):
        Money(True, "EUR")
    with pytest.raises(TypeError):
        Money(1.0, "EUR")
    with pytest.raises(TypeError):
        Money("100", "EUR")
    with pytest.raises(TypeError):
        Money(100, 978)


def test_invalid_currency_raises_value_error():
    for bad in ("eur", "EURO", "E1R", "", "EU", "€UR"):
        with pytest.raises(ValueError):
            Money(1, bad)


def test_allocate_invalid_ratios():
    with pytest.raises(ValueError):
        eur(100).allocate([])
    with pytest.raises(ValueError):
        eur(100).allocate([1, -1])
    with pytest.raises(ValueError):
        eur(100).allocate([0, 0])
    with pytest.raises(TypeError):
        eur(100).allocate([True, 1])
    with pytest.raises(TypeError):
        eur(100).allocate([1.5, 1])


def test_from_decimal_rejects_bad_text():
    with pytest.raises(ValueError):
        Money.from_decimal("12.345", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("abc", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("1.00", "eur")


def test_str_zero_and_large_amounts():
    assert str(Money(0, "USD")) == "0.00 USD"
    assert str(eur(-1234)) == "-12.34 EUR"
    assert str(eur(5)) == "0.05 EUR"
    assert str(eur(123456)) == "1234.56 EUR"


def test_currency_with_trailing_newline_or_space_is_rejected():
    with pytest.raises(ValueError):
        Money(1, "EUR\n")
    with pytest.raises(ValueError):
        Money(1, "EUR ")


def test_deleting_an_attribute_raises_attribute_error():
    m = Money(5, "EUR")
    with pytest.raises(AttributeError):
        del m.amount
    with pytest.raises(AttributeError):
        del m.currency
    assert m == Money(5, "EUR")
