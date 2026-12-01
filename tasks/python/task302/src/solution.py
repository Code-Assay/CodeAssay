from decimal import ROUND_HALF_EVEN, Decimal, localcontext

STYLES = ("minus", "parens", "trailing")


def format_number(value, decimals: int = 2, thousands: str = ",", decimal_mark: str = ".", negative: str = "minus") -> str:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value must be an int or float")
    if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
        raise ValueError("decimals must be a non-negative int")
    if not decimal_mark or thousands == decimal_mark:
        raise ValueError("decimal_mark must be non-empty and differ from thousands")
    if negative not in STYLES:
        raise ValueError(f"unknown negative style: {negative!r}")
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError("value must be finite")
    quantum = Decimal(1).scaleb(-decimals)
    with localcontext() as ctx:
        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
        rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
    is_negative = rounded < 0
    digits = f"{abs(rounded):f}"
    int_part, _, frac_part = digits.partition(".")
    groups = []
    while len(int_part) > 3:
        groups.insert(0, int_part[-3:])
        int_part = int_part[:-3]
    groups.insert(0, int_part)
    body = thousands.join(groups)
    if decimals:
        body += decimal_mark + frac_part.ljust(decimals, "0")
    if not is_negative:
        return body
    if negative == "minus":
        return "-" + body
    if negative == "parens":
        return "(" + body + ")"
    return body + "-"


def parse_number(text: str, thousands: str = ",", decimal_mark: str = ".") -> float:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty str")
    text = text.strip()
    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative, text = True, text[1:-1]
        if text.startswith("-") or text.endswith("-"):
            raise ValueError("parentheses and a sign cannot be combined")
    leading = text.startswith("-")
    trailing = text.endswith("-")
    if leading and trailing:
        raise ValueError("both a leading and a trailing sign")
    if leading:
        negative, text = True, text[1:]
    elif trailing:
        negative, text = True, text[:-1]
    if thousands:
        text = text.replace(thousands, "")
    text = text.replace(decimal_mark, ".", 1)
    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
        raise ValueError("not a number")
    result = float(text)
    return -result if negative else result
