import pytest

from src.solution import render_inline


def test_worked_examples():
    assert render_inline("a **b** `<c>` [d](/e?x=1&y=2)") == (
        'a <strong>b</strong> <code>&lt;c&gt;</code> <a href="/e?x=1&amp;y=2">d</a>')
    assert render_inline("*x") == "*x"


def test_non_str_raises_type_error():
    with pytest.raises(TypeError):
        render_inline(None)


def test_escaped_markers_are_literal():
    assert render_inline("\\*not\\* \\`no\\` \\[x\\](y) \\\\") == "*not* `no` [x](y) \\"


def test_code_span_is_verbatim_and_escaped():
    assert render_inline("`**a** [b](c) & <d>`") == "<code>**a** [b](c) &amp; &lt;d&gt;</code>"


def test_link_label_and_href_escaping():
    assert render_inline('[a<b>](u"v&w)') == '<a href="u&quot;v&amp;w">a&lt;b&gt;</a>'


def test_link_with_nested_bracket_is_literal_and_emphasis_inside_label_not_rendered():
    assert render_inline("[a[b]](c)") == "[a[b]](c)"
    assert render_inline("[*x*](c)") == '<a href="c">*x*</a>'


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
