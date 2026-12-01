"""One rounding rule for every value that is printed.

Rule. A value is computed unrounded and rounded once, in decimal arithmetic, with halves rounded away
from zero (0.85 gives 0.9, -0.25 gives -0.3). A difference is taken before rounding.

How the unrounded value enters:
  a ratio of counts      as an exact fraction (`ratio`, or a `fractions.Fraction`), so that a tie is a real tie
  text of a stored file  as the decimal number that the text states
  a float                as the shortest decimal number that gives the same float (`repr`), which is the
                         number a reader sees when the float is written to a file without rounding

The format rule of Python (`f"{x:.1f}"`) is another rule. It rounds the binary value of the float, so a
decimal tie can go either way: `f"{0.85:.1f}"` is `0.8` and `f"{61.25:.1f}"` is `61.2`. The table code
(`make_tables.py`) and the numerical audit (`fb5_audit.py`) both call this module. The scripts
`fb5_correctness.py`, `fb5_prompts.py`, `fb5_quality.py` and `fb5_instrument.py` hold the same expression
for floats (`Decimal(repr(x))`, rounding mode ROUND_HALF_UP of the decimal module, which rounds a half
away from zero).

This module was added after the results of the study were known.
It changes no printed value (see reports/r3_fb6/rounding_check.csv).
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction


def as_decimal(x) -> Decimal:
    """The decimal number that stands for x. Exact for Decimal, int and text; shortest representation for a float."""
    if isinstance(x, Decimal):
        return x
    if isinstance(x, bool):
        raise TypeError("a truth value is not a number to round")
    if isinstance(x, int):
        return Decimal(x)
    if isinstance(x, str):
        return Decimal(x.strip())
    return Decimal(repr(float(x)))


def round_half_away(x, n: int) -> Decimal:
    """x rounded once to n decimals, halves away from zero. The result has n decimals."""
    if isinstance(x, Fraction):
        scaled = abs(x) * 10 ** n
        whole = scaled.numerator // scaled.denominator
        if 2 * (scaled - whole) >= 1:
            whole += 1
        d = Decimal(whole).scaleb(-n)
        return -d if x < 0 else d
    return as_decimal(x).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)


def fmt(x, n: int, sign: bool = False) -> str:
    """Text of x with n decimals under the rule. With sign, a value that is not negative gets a plus sign."""
    d = round_half_away(x, n)
    s = format(d, "f")
    return "+" + s if sign and d >= 0 and not s.startswith("-") else s


def ratio(numerator: int, denominator: int, scale: int = 100) -> Fraction:
    """scale * numerator / denominator as an exact fraction, for a share of counts in percent."""
    return Fraction(scale * numerator, denominator)
