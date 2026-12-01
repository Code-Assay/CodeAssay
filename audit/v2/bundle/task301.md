# task301: Inline Markdown to HTML

## Description

Implement render_inline(text: str) -> str that converts one line of inline Markdown to HTML in a single left-to-right pass with a stack and without regular expressions. Rules: a backslash before one of the characters * ` [ ] ( ) or backslash emits that character literally (as escaped text where needed); a backtick starts a code span that runs to the next backtick, whose content is HTML-escaped (& < > become &amp; &lt; &gt;) and inside which no other syntax applies, and an unmatched backtick is emitted literally; '**' and '*' are emphasis markers, read at a position that starts with an asterisk as follows: if the innermost open marker is '*', the position is read as a single '*' that closes it; otherwise two consecutive asterisks are read as '**' and one as '*'; a marker equal to the innermost open marker closes it (strong for '**', em for '*') and any other marker is pushed as a new opener; markers still open at the end are emitted literally in place, so '***x***' gives <strong><em>x</em></strong>, '*x' gives '*x', and '**a *b** c*' gives '**a <em>b</em><em> c</em>'; '[label](url)' with no nested brackets in the label and no square bracket in the url becomes <a href="url">label</a> where the url has & " < > escaped and the label is rendered as ordinary text with escaping, and a '[' that does not complete the pattern is literal; the look-ahead for ']' and ')' stops at the next '[' (and, for ')', at the next ']'), so the whole render is linear in the length of the text even for a long run of unmatched brackets; every other & < > in ordinary text is escaped. Non-str input raises TypeError; an empty string returns ''. Example: render_inline('a **b** `<c>` [d](/e?x=1&y=2)') == 'a <strong>b</strong> <code>&lt;c&gt;</code> <a href="/e?x=1&amp;y=2">d</a>' and render_inline('*x') == '*x'.

## Reference solution (src/solution.py)

```python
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
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import render_inline


def test_worked_examples():
    assert render_inline("a **b** `<c>` [d](/e?x=1&y=2)") == (
        'a <strong>b</strong> <code>&lt;c&gt;</code> <a href="/e?x=1&amp;y=2">d</a>')
    assert render_inline("*x") == "*x"


def test_italic_and_bold_basic():
    assert render_inline("*i* and **b**") == "<em>i</em> and <strong>b</strong>"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        render_inline(None)


def test_nested_bold_and_italic():
    assert render_inline("***x***") == "<strong><em>x</em></strong>"
    assert render_inline("**a *b* c**") == "<strong>a <em>b</em> c</strong>"


def test_escaped_markers_are_literal():
    assert render_inline("\\*not\\* \\`no\\` \\[x\\](y) \\\\") == "*not* `no` [x](y) \\"


def test_unmatched_markers_stay_literal():
    assert render_inline("a ** b") == "a ** b"
    assert render_inline("`open") == "`open"
    assert render_inline("[x](y") == "[x](y"
    assert render_inline("[x] (y)") == "[x] (y)"


def test_code_span_is_verbatim_and_escaped():
    assert render_inline("`**a** [b](c) & <d>`") == "<code>**a** [b](c) &amp; &lt;d&gt;</code>"


def test_text_escaping_outside_code():
    assert render_inline("1 < 2 & 3 > 0") == "1 &lt; 2 &amp; 3 &gt; 0"


def test_link_label_and_href_escaping():
    assert render_inline('[a<b>](u"v&w)') == '<a href="u&quot;v&amp;w">a&lt;b&gt;</a>'


def test_empty_string_and_plain_text():
    assert render_inline("") == ""
    assert render_inline("plain words") == "plain words"


def test_link_with_nested_bracket_is_literal_and_emphasis_inside_label_not_rendered():
    assert render_inline("[a[b]](c)") == "[a[b]](c)"
    assert render_inline("[*x*](c)") == '<a href="c">*x*</a>'


def test_innermost_single_star_closes_first():
    assert render_inline("**a *b** c*") == "**a <em>b</em><em> c</em>"
    assert render_inline("*a **b* c**") == "<em>a </em><em>b</em> c**"


def test_trailing_backslash_empty_spans_and_link_edges():
    import signal

    assert render_inline("a\\") == "a\\"
    assert render_inline("x``y") == "x<code></code>y"
    assert render_inline("[](u)") == '<a href="u"></a>'
    assert render_inline("[a]()") == '<a href="">a</a>'
    assert render_inline("[[a](b)") == '[<a href="b">a</a>'
    assert render_inline("[a)](b)") == '<a href="b">a)</a>'
    assert render_inline("[a](b)c") == '<a href="b">a</a>c'

    # an unmatched backtick after other text; a time limit turns a non-terminating scan into a failure
    def _timeout(signum, frame):
        raise TimeoutError("render_inline did not return")

    previous = signal.signal(signal.SIGALRM, _timeout)
    signal.alarm(5)
    try:
        assert render_inline("ab`") == "ab`"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def test_many_unmatched_brackets_render_in_linear_time():
    import time
    text = "[" * 200000
    started = time.perf_counter()
    assert render_inline(text) == text
    assert time.perf_counter() - started < 1.0
    text = "[a](" * 50000
    started = time.perf_counter()
    assert render_inline(text) == text
    assert time.perf_counter() - started < 1.0
    assert render_inline("[d](/e?x=[1])") == "[d](/e?x=[1])"
```
