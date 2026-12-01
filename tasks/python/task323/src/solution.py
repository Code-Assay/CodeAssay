import functools
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from typing import Any

_CURRENCY = re.compile(r"^[A-Z]{3}$")


class CurrencyMismatch(ValueError):
    pass


@functools.total_ordering
class Money:
    __slots__ = ("amount", "currency")

    def __init__(self, amount: int, currency: str) -> None:
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise TypeError("amount must be int")
        if not isinstance(currency, str):
            raise TypeError("currency must be str")
        if not _CURRENCY.fullmatch(currency):
            raise ValueError(f"invalid currency: {currency!r}")
        object.__setattr__(self, "amount", amount)
        object.__setattr__(self, "currency", currency)

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("Money is immutable")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("Money is immutable")

    @classmethod
    def from_decimal(cls, text: str, currency: str) -> "Money":
        try:
            value = Decimal(text)
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(f"not a decimal number: {text!r}")
        if not value.is_finite() or -value.as_tuple().exponent > 2:
            raise ValueError("at most two fraction digits allowed")
        return cls(int(value * 100), currency)

    def _same(self, other: Any) -> None:
        if not isinstance(other, Money):
            raise TypeError("expected Money")
        if other.currency != self.currency:
            raise CurrencyMismatch(f"{self.currency} vs {other.currency}")

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Money) and (self.amount, self.currency) == (other.amount, other.currency)

    def __hash__(self) -> int:
        return hash((self.amount, self.currency))

    def __add__(self, other: "Money") -> "Money":
        self._same(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._same(other)
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, factor: float) -> "Money":
        if isinstance(factor, bool) or not isinstance(factor, (int, float)):
            raise TypeError("factor must be int or float")
        product = Decimal(self.amount) * Decimal(str(factor))
        return Money(int(product.quantize(Decimal("1"), rounding=ROUND_HALF_EVEN)), self.currency)

    def __lt__(self, other: "Money") -> bool:
        self._same(other)
        return self.amount < other.amount

    def allocate(self, ratios: list[int]) -> list["Money"]:
        if not isinstance(ratios, list) or any(isinstance(r, bool) or not isinstance(r, int) for r in ratios):
            raise TypeError("ratios must be a list of ints")
        total = sum(ratios)
        if not ratios or any(r < 0 for r in ratios) or total <= 0:
            raise ValueError("ratios must be non-negative with a positive sum")
        parts = [self.amount * r // total for r in ratios]
        leftover = self.amount - sum(parts)
        for i in range(leftover):
            parts[i] += 1
        return [Money(p, self.currency) for p in parts]

    def __str__(self) -> str:
        sign = "-" if self.amount < 0 else ""
        units, cents = divmod(abs(self.amount), 100)
        return f"{sign}{units}.{cents:02d} {self.currency}"

    def __repr__(self) -> str:
        return f"Money({self.amount!r}, {self.currency!r})"
