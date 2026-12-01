import pytest

from src.solution import CurrencyMismatch, Money


def eur(amount):
    return Money(amount, "EUR")


def test_worked_example():
    assert Money(100, "EUR").allocate([1, 1, 1]) == [Money(34, "EUR"), Money(33, "EUR"), Money(33, "EUR")]


def test_add_sub_and_str():
    total = eur(1050) + eur(199)
    assert total == eur(1249)
    assert str(total) == "12.49 EUR"
    assert eur(100) - eur(250) == eur(-150)
    assert str(eur(100) - eur(250)) == "-1.50 EUR"
    assert repr(eur(1234)) == "Money(1234, 'EUR')"


def test_allocate_edge_cases_sum_exactly():
    assert eur(1000).allocate([3, 7]) == [eur(300), eur(700)]
    assert eur(5).allocate([1, 1, 1]) == [eur(2), eur(2), eur(1)]
    assert eur(1).allocate([0, 1]) == [eur(0), eur(1)]
    assert eur(1).allocate([0, 1, 1]) == [eur(1), eur(0), eur(0)]
    parts = eur(-100).allocate([1, 1, 1])
    assert sum(p.amount for p in parts) == -100
    assert parts == [eur(-33), eur(-33), eur(-34)]
    assert eur(0).allocate([1]) == [eur(0)]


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


def test_multiply_rounds_half_even():
    assert eur(100) * 0.125 == eur(12)
    assert eur(100) * 0.135 == eur(14)
    assert eur(100) * 0.115 == eur(12)
    assert eur(1000) * 1.5 == eur(1500)
    assert eur(7) * 3 == eur(21)
    assert eur(-100) * 0.125 == eur(-12)


def test_amount_type_errors():
    with pytest.raises(TypeError):
        Money(True, "EUR")
    with pytest.raises(TypeError):
        Money(1.0, "EUR")
    with pytest.raises(TypeError):
        Money("100", "EUR")
    with pytest.raises(TypeError):
        Money(100, 978)


def test_from_decimal_parses_text():
    assert Money.from_decimal("12.34", "EUR") == eur(1234)
    assert Money.from_decimal("0.5", "EUR") == eur(50)
    assert Money.from_decimal("-0.05", "EUR") == eur(-5)
    assert Money.from_decimal("7", "USD") == Money(700, "USD")
    assert str(Money.from_decimal("-0.05", "EUR")) == "-0.05 EUR"


def test_invalid_currency_raises_value_error():
    for bad in ("eur", "EURO", "E1R", "", "EU", "€UR"):
        with pytest.raises(ValueError):
            Money(1, bad)


def test_immutable_and_hashable():
    m = eur(5)
    with pytest.raises(AttributeError):
        m.amount = 6
    with pytest.raises(AttributeError):
        m.currency = "USD"
    assert m == eur(5)
    assert hash(eur(5)) == hash(Money(5, "EUR"))
    assert len({eur(5), eur(5), Money(5, "USD")}) == 2
    assert {eur(5): "a"}[Money(5, "EUR")] == "a"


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


def test_comparisons_within_currency_and_equality_across():
    assert eur(1) < eur(2)
    assert eur(2) <= eur(2)
    assert not eur(2) < eur(2)
    assert eur(3) > eur(2)
    assert eur(2) >= eur(2)
    assert not eur(1) >= eur(2)
    assert eur(1) != Money(1, "USD")
    assert (eur(1) == 1) is False


def test_from_decimal_rejects_bad_text():
    with pytest.raises(ValueError):
        Money.from_decimal("12.345", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("abc", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("1.00", "eur")


def test_multiply_and_add_with_wrong_operand_types():
    with pytest.raises(TypeError):
        eur(100) * True
    with pytest.raises(TypeError):
        eur(100) * eur(2)
    with pytest.raises(TypeError):
        eur(100) * "2"
    with pytest.raises(TypeError):
        eur(100) + 100


def test_str_zero_and_large_amounts():
    assert str(Money(0, "USD")) == "0.00 USD"
    assert str(eur(-1234)) == "-12.34 EUR"
    assert str(eur(5)) == "0.05 EUR"
    assert str(eur(123456)) == "1234.56 EUR"


def test_negative_ratio_with_positive_total_is_rejected():
    money = Money(100, "EUR")
    with pytest.raises(ValueError):
        money.allocate([3, -1])
    with pytest.raises(ValueError):
        money.allocate([-2, 5, 1])


def test_currency_with_trailing_newline_or_space_is_rejected():
    with pytest.raises(ValueError):
        Money(1, "EUR\n")
    with pytest.raises(ValueError):
        Money(1, "EUR ")


def test_from_decimal_counts_fraction_digits_as_written():
    with pytest.raises(ValueError):
        Money.from_decimal("1.230", "EUR")
    with pytest.raises(ValueError):
        Money.from_decimal("1.000", "EUR")
    assert Money.from_decimal("1.20", "EUR") == Money(120, "EUR")


def test_deleting_an_attribute_raises_attribute_error():
    m = Money(5, "EUR")
    with pytest.raises(AttributeError):
        del m.amount
    with pytest.raises(AttributeError):
        del m.currency
    assert m == Money(5, "EUR")
