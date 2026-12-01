UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                     "seventeen", "eighteen", "nineteen"])}
TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}


def words_to_int(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    words = [w for w in text.lower().replace("-", " ").split() if w != "and"]
    if not words:
        raise ValueError("empty text")
    negative = False
    if words[0] in ("minus", "negative"):
        negative = True
        words = words[1:]
        if not words:
            raise ValueError("sign without a number")
    if "zero" in words:
        if words != ["zero"]:
            raise ValueError("zero cannot be combined with other words")
        return 0
    total = 0
    group = 0          # value of the current group below 1000
    last = None        # kind of the previous word within the group: unit, tens, hundred
    last_scale = None  # magnitude of the last scale word
    for word in words:
        if word in UNITS:
            value = UNITS[word]
            if last == "unit" or (last == "tens" and value >= 10):
                raise ValueError(f"unexpected number word {word!r}")
            group += value
            last = "unit"
        elif word in TENS:
            if last in ("unit", "tens"):
                raise ValueError(f"unexpected tens word {word!r}")
            group += TENS[word]
            last = "tens"
        elif word == "hundred":
            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
                raise ValueError("misplaced 'hundred'")
            group = (group or 1) * 100
            last = "hundred"
        elif word in SCALES:
            scale = SCALES[word]
            if last_scale is not None and scale >= last_scale:
                raise ValueError(f"misordered or repeated scale word {word!r}")
            total += (group or 1) * scale
            group, last, last_scale = 0, None, scale
        else:
            raise ValueError(f"unknown word {word!r}")
    total += group
    return -total if negative else total
