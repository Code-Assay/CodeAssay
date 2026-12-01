# task247: Link Header Parser

## Description

Implement parse_link(header: str) -> list[dict] and find_rel(header: str, rel: str) -> str | None for the HTTP Link header of RFC 8288. Links are separated by commas and each link is a URI reference in angle brackets followed by zero or more parameters, each introduced by a semicolon, of the form name=value or a bare name. Commas and semicolons inside double-quoted values or inside the angle brackets do not separate anything. Each returned dict has the key 'url' with the text between the angle brackets, plus one key per parameter with the name lowercased and stripped; a quoted value has its quotes removed, an unquoted value is kept as is, and a bare name maps to True. The value of the rel parameter is additionally split on whitespace into a list of strings. When a parameter name repeats within one link, the first occurrence is kept. Whitespace around links, parameters, and the equals sign is ignored. Any text between the closing angle bracket and the first semicolon other than whitespace raises ValueError. An empty or whitespace-only header returns []. A link that does not start with '<' or lacks the closing '>', an unbalanced double quote, or a parameter with an empty name raises ValueError. find_rel returns the url of the first link whose rel list contains rel (compared case-insensitively), or None. Example: find_rel('<https://x/?page=2>; rel="next", <https://x/?page=9>; rel="last"', 'last') == 'https://x/?page=9' and parse_link('<https://x/a>; rel="next prev"; title="a, b"') == [{'url': 'https://x/a', 'rel': ['next', 'prev'], 'title': 'a, b'}].

## Reference solution (src/solution.py)

```python
def _split(text: str, sep: str) -> list[str]:
    """Split on sep outside double quotes and outside angle brackets."""
    parts, buf, quoted, angle = [], [], False, False
    for ch in text:
        if ch == '"' and not angle:
            quoted = not quoted
        elif ch == "<" and not quoted:
            angle = True
        elif ch == ">" and not quoted:
            angle = False
        if ch == sep and not quoted and not angle:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if quoted:
        raise ValueError("unbalanced double quote")
    parts.append("".join(buf))
    return parts


def _parse_one(link: str) -> dict:
    link = link.strip()
    if not link.startswith("<") or ">" not in link:
        raise ValueError(f"link must be in angle brackets: {link!r}")
    close = link.index(">")
    result: dict = {"url": link[1:close]}
    rest = link[close + 1:].strip()
    if rest and not rest.startswith(";"):
        raise ValueError("text after the closing bracket must start with a semicolon")
    for param in _split(rest, ";")[1:]:
        param = param.strip()
        if not param:
            continue
        name, sep, value = param.partition("=")
        name = name.strip().lower()
        if not name:
            raise ValueError("parameter with empty name")
        if name in result:
            continue
        if not sep:
            result[name] = True
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        result[name] = value.split() if name == "rel" else value
    return result


def parse_link(header: str) -> list[dict]:
    if not isinstance(header, str):
        raise TypeError("header must be a str")
    if not header.strip():
        return []
    return [_parse_one(part) for part in _split(header, ",")]


def find_rel(header: str, rel: str) -> str | None:
    wanted = rel.lower()
    for link in parse_link(header):
        rels = link.get("rel")
        if isinstance(rels, list) and any(r.lower() == wanted for r in rels):
            return link["url"]
    return None
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import find_rel, parse_link

PAGES = '<https://x/?page=2>; rel="next", <https://x/?page=9>; rel="last"'


def test_worked_examples():
    assert find_rel(PAGES, "last") == "https://x/?page=9"
    assert parse_link('<https://x/a>; rel="next prev"; title="a, b"') == [
        {"url": "https://x/a", "rel": ["next", "prev"], "title": "a, b"}
    ]


def test_two_links_are_split_on_commas():
    links = parse_link(PAGES)
    assert [l["url"] for l in links] == ["https://x/?page=2", "https://x/?page=9"]
    assert links[0]["rel"] == ["next"]


def test_missing_angle_brackets_raise_value_error():
    with pytest.raises(ValueError):
        parse_link('https://x/a; rel="next"')
    with pytest.raises(ValueError):
        parse_link('<https://x/a; rel="next"')


def test_empty_header_returns_empty_list():
    assert parse_link("") == []
    assert parse_link("   ") == []


def test_comma_inside_url_does_not_split():
    assert parse_link("<https://x/a,b>; rel=next")[0]["url"] == "https://x/a,b"


def test_unbalanced_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_link('<https://x/a>; title="oops')


def test_bare_parameter_and_unquoted_value():
    link = parse_link("<https://x/a>; crossorigin; type=text/css")[0]
    assert link["crossorigin"] is True
    assert link["type"] == "text/css"


def test_empty_parameter_name_raises_value_error():
    with pytest.raises(ValueError):
        parse_link("<https://x/a>; =value")


def test_first_duplicate_parameter_wins_and_names_lowercased():
    link = parse_link('<https://x/a>; REL="a"; rel="b"')[0]
    assert link["rel"] == ["a"]


def test_find_rel_is_case_insensitive_and_returns_none_when_absent():
    assert find_rel(PAGES, "NEXT") == "https://x/?page=2"
    assert find_rel(PAGES, "prev") is None


def test_whitespace_around_tokens_is_ignored():
    link = parse_link('  < https://x/a >  ;  rel = "next"  ')[0]
    assert link["url"] == " https://x/a "
    assert link["rel"] == ["next"]


def test_link_without_rel_is_skipped_by_find_rel():
    assert find_rel('<https://x/a>; title="t", <https://x/b>; rel="up"', "up") == "https://x/b"


def test_semicolon_inside_quoted_value_does_not_split():
    link = parse_link('<https://x/a>; title="a; b"; rel=next')[0]
    assert link["title"] == "a; b"
    assert link["rel"] == ["next"]


def test_text_after_closing_bracket_and_missing_opening_bracket_raise():
    with pytest.raises(ValueError):
        parse_link("<https://x/a>junk; rel=next")
    with pytest.raises(ValueError):
        parse_link("https://x/a>; rel=next")


def test_empty_parameters_and_later_parameters_after_duplicate():
    link = parse_link('<https://x/a>; ; rel=next; rel=prev; title=""; type=t')[0]
    assert link["rel"] == ["next"]
    assert link["title"] == ""
    assert link["type"] == "t"
```
