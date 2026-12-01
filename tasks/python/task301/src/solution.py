_ESCAPABLE = set("*`[]()\\")


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _scan_to(text: str, start: int, target: str, stop: str):
    """Index of the next target character at or after start, or None when one of the
    stop characters (or the end of the text) comes first."""
    for k in range(start, len(text)):
        if text[k] == target:
            return k
        if text[k] in stop:
            return None
    return None


def _attr(text: str) -> str:
    return _esc(text).replace('"', "&quot;")


def render_inline(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    out: list = []            # rendered pieces; markers are placeholders until closed
    stack: list = []          # (marker, index in out) for open emphasis markers
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n and text[i + 1] in _ESCAPABLE:
            out.append(_esc(text[i + 1]))
            i += 2
        elif ch == "`":
            end = text.find("`", i + 1)
            if end < 0:
                out.append("`")
                i += 1
            else:
                out.append("<code>" + _esc(text[i + 1:end]) + "</code>")
                i = end + 1
        elif ch == "*":
            if stack and stack[-1][0] == "*":
                marker = "*"
            else:
                marker = "**" if text.startswith("**", i) else "*"
            if stack and stack[-1][0] == marker:
                _, pos = stack.pop()
                tag = "strong" if marker == "**" else "em"
                out[pos] = f"<{tag}>"
                out.append(f"</{tag}>")
            else:
                stack.append((marker, len(out)))
                out.append(marker)
            i += len(marker)
        elif ch == "[":
            # look ahead only as far as the next bracket, so a run of unmatched
            # brackets costs one step each and the whole render stays linear
            close = _scan_to(text, i + 1, "]", "[")
            if close is not None and text.startswith("(", close + 1):
                end = _scan_to(text, close + 2, ")", "[]")
                if end is not None:
                    out.append(f'<a href="{_attr(text[close + 2:end])}">{_esc(text[i + 1:close])}</a>')
                    i = end + 1
                    continue
            out.append("[")
            i += 1
        else:
            out.append(_esc(ch))
            i += 1
    return "".join(out)
