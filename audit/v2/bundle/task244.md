# task244: Conditional Request Evaluator

## Description

Implement parse_etags(header: str) -> list[tuple[bool, str]], matches(header: str, current_etag: str | None, strong: bool) -> bool, and should_send_304(if_none_match: str | None, current_etag: str) -> bool for the entity-tag rules of RFC 7232. An If-None-Match or If-Match header value is either the single character '*' or a comma-separated list of entity tags; an entity tag is an opaque string in double quotes, optionally prefixed with 'W/' to mark it weak. parse_etags returns (weak, opaque) pairs in order, where opaque is the text inside the quotes without the quotes, and returns [(False, '*')] for '*'. A comma inside the quotes is part of the opaque text, and the quoted tag '"*"' is an ordinary tag, not the wildcard. It raises ValueError for an empty header, a tag that is not double-quoted, an unbalanced quote, a prefix other than 'W/', or '*' mixed with tags. matches parses the header and the current_etag (which is a single tag string in the same syntax, or None when the resource has no representation). With strong False, weak comparison is used: two tags match when their opaque parts are equal, ignoring weakness. With strong True, two tags match only when both are strong and their opaque parts are equal. A header of '*' matches whenever current_etag is not None and never matches when it is None; a list never matches when current_etag is None. should_send_304 returns False when if_none_match is None and otherwise returns matches(if_none_match, current_etag, strong=False). Example: parse_etags('W/"a", "b"') == [(True, 'a'), (False, 'b')]; matches('W/"a"', '"a"', strong=False) is True; matches('W/"a"', '"a"', strong=True) is False; should_send_304('*', '"x"') is True.

## Reference solution (src/solution.py)

```python
def _parse_tag(text: str) -> tuple[bool, str]:
    text = text.strip()
    weak = False
    if text.startswith("W/"):
        weak = True
        text = text[2:]
    if len(text) < 2 or text[0] != '"' or text[-1] != '"' or '"' in text[1:-1]:
        raise ValueError(f"malformed entity tag: {text!r}")
    return weak, text[1:-1]


def _split_tags(header: str) -> list[str]:
    parts, buf, quoted = [], [], False
    for ch in header:
        if ch == '"':
            quoted = not quoted
        if ch == "," and not quoted:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def parse_etags(header: str) -> list[tuple[bool, str]]:
    if not isinstance(header, str) or not header.strip():
        raise ValueError("empty header")
    if header.strip() == "*":
        return [(False, "*")]
    tags = []
    for part in _split_tags(header):
        if part.strip() == "*":
            raise ValueError("'*' cannot be mixed with entity tags")
        tags.append(_parse_tag(part))
    return tags


def matches(header: str, current_etag: str | None, strong: bool) -> bool:
    tags = parse_etags(header)
    if current_etag is None:
        return False
    if header.strip() == "*":
        return True
    cur_weak, cur_opaque = _parse_tag(current_etag)
    for weak, opaque in tags:
        if opaque != cur_opaque:
            continue
        if strong and (weak or cur_weak):
            continue
        return True
    return False


def should_send_304(if_none_match: str | None, current_etag: str) -> bool:
    if if_none_match is None:
        return False
    return matches(if_none_match, current_etag, strong=False)
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import matches, parse_etags, should_send_304


def test_worked_examples():
    assert parse_etags('W/"a", "b"') == [(True, "a"), (False, "b")]
    assert matches('W/"a"', '"a"', strong=False) is True
    assert matches('W/"a"', '"a"', strong=True) is False
    assert should_send_304("*", '"x"') is True


def test_strong_comparison_requires_both_strong():
    assert matches('"a"', '"a"', strong=True) is True
    assert matches('"a"', 'W/"a"', strong=True) is False


def test_unquoted_tag_raises_value_error():
    with pytest.raises(ValueError):
        parse_etags("abc")
    with pytest.raises(ValueError):
        parse_etags('"abc')


def test_star_parses_to_single_marker():
    assert parse_etags("*") == [(False, "*")]
    assert parse_etags(" * ") == [(False, "*")]


def test_star_never_matches_missing_representation():
    assert matches("*", None, strong=False) is False
    assert matches('"a"', None, strong=False) is False


def test_star_mixed_with_tags_raises_value_error():
    with pytest.raises(ValueError):
        parse_etags('*, "a"')


def test_weak_comparison_ignores_weakness_on_both_sides():
    assert matches('"a"', 'W/"a"', strong=False) is True
    assert matches('W/"a"', 'W/"a"', strong=False) is True
    assert matches('W/"a"', 'W/"a"', strong=True) is False


def test_empty_header_raises_value_error():
    with pytest.raises(ValueError):
        parse_etags("")
    with pytest.raises(ValueError):
        parse_etags("   ")


def test_list_matches_any_member():
    assert matches('"x", "y", W/"z"', '"z"', strong=False) is True
    assert matches('"x", "y"', '"z"', strong=False) is False


def test_bad_prefix_and_inner_quote_raise_value_error():
    with pytest.raises(ValueError):
        parse_etags('w/"a"')
    with pytest.raises(ValueError):
        parse_etags('"a"b"')


def test_should_send_304_without_header_is_false():
    assert should_send_304(None, '"a"') is False
    assert should_send_304('"a"', '"a"') is True
    assert should_send_304('"b"', '"a"') is False


def test_opaque_comparison_is_case_sensitive():
    assert matches('"A"', '"a"', strong=False) is False


def test_empty_opaque_tag_is_valid():
    assert parse_etags('""') == [(False, "")]
    assert matches('""', '""', strong=True) is True


def test_stray_quotes_inside_or_around_a_tag_are_malformed():
    for bad in ('"""', '"a""', '"', 123):
        with pytest.raises(ValueError):
            parse_etags(bad)


def test_strong_match_found_after_a_weak_tag_with_same_opaque():
    assert matches('W/"a", "a"', '"a"', strong=True) is True
    assert should_send_304('W/"a"', '"a"') is True


def test_comma_inside_quotes_is_part_of_the_tag():
    assert parse_etags('"a,b"') == [(False, "a,b")]
    assert parse_etags('W/"a,b", "c"') == [(True, "a,b"), (False, "c")]
    assert matches('"a,b"', '"a,b"', strong=True) is True


def test_quoted_star_is_an_ordinary_tag_not_the_wildcard():
    assert matches('"*"', '"x"', strong=False) is False
    assert matches('"*"', '"*"', strong=True) is True
    assert should_send_304('"*"', '"x"') is False
```
