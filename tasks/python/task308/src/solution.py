def _pairs(brackets: str) -> tuple:
    if len(brackets) % 2:
        raise ValueError("brackets must have an even length")
    opening = {brackets[i]: brackets[i + 1] for i in range(0, len(brackets), 2)}
    closing = set(brackets[1::2])
    return opening, closing


def depth_profile(text: str, brackets: str = "()[]{}") -> list:
    opening, closing = _pairs(brackets)
    stack: list = []
    profile = []
    for ch in text:
        if ch in opening:
            stack.append(opening[ch])
        elif ch in closing:
            if not stack or stack[-1] != ch:
                raise ValueError(f"unexpected closing bracket {ch!r}")
            stack.pop()
        profile.append(len(stack))
    if stack:
        raise ValueError("unclosed bracket")
    return profile


def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "\"'") -> list:
    opening, closing = _pairs(brackets)
    if not sep:
        raise ValueError("sep must not be empty")
    if any(ch in brackets or ch in quotes for ch in sep):
        raise ValueError("sep must not be a bracket or quote character")
    if set(brackets) & set(quotes):
        raise ValueError("a character cannot be both a bracket and a quote")
    parts = []
    buf: list = []
    stack: list = []
    quote = None
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if quote:
            if ch == "\\" and i + 1 < n:
                buf.append(text[i:i + 2])
                i += 2
                continue
            if ch == quote:
                quote = None
            buf.append(ch)
        elif ch in quotes:
            quote = ch
            buf.append(ch)
        elif ch in opening:
            stack.append(opening[ch])
            buf.append(ch)
        elif ch in closing:
            if not stack or stack[-1] != ch:
                raise ValueError(f"unexpected closing bracket {ch!r}")
            stack.pop()
            buf.append(ch)
        elif not stack and text.startswith(sep, i):
            parts.append("".join(buf).strip())
            buf = []
            i += len(sep)
            continue
        else:
            buf.append(ch)
        i += 1
    if quote:
        raise ValueError("unterminated quote")
    if stack:
        raise ValueError("unclosed bracket")
    parts.append("".join(buf).strip())
    return parts
