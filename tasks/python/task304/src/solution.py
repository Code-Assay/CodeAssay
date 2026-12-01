_CODES = {}
for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
    for _ch in _letters:
        _CODES[_ch] = _digit
_SEPARATORS = set("HW")


def soundex(name: str) -> str:
    if not isinstance(name, str):
        raise TypeError("name must be a str")
    letters = [ch.upper() for ch in name if ch.isascii() and ch.isalpha()]
    if not letters:
        raise ValueError("name has no ASCII letters")
    code = letters[0]
    last_digit = _CODES.get(letters[0])
    for ch in letters[1:]:
        digit = _CODES.get(ch)
        if digit is None:
            if ch not in _SEPARATORS:
                last_digit = None
            continue
        if digit != last_digit:
            code += digit
            if len(code) == 4:
                break
        last_digit = digit
    return (code + "000")[:4]


def same_sound(a: str, b: str) -> bool:
    return soundex(a) == soundex(b)
