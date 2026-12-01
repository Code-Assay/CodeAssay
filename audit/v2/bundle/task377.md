# task377: Content Negotiation

## Description

Implement parse_accept(header: str) -> list[tuple[str, float, dict[str, str]]] and choose(header: str, available: list[str]) -> str | None for HTTP Accept headers. parse_accept splits the header on ',' into entries, skips entries that are empty after stripping, and returns one (media_type, q, params) tuple per entry in header order. Each entry is split on ';' with whitespace around every part ignored: the first part is the media type, which must contain exactly one '/' (ValueError otherwise) and is lowercased; every other part must have the form name=value (ValueError otherwise) with the name lowercased and the value kept as is; the parameter named q is parsed with float and must be between 0 and 1 inclusive, raising ValueError when it is not a number or is outside that range; q defaults to 1.0; params holds the other parameters and never contains q. An empty header returns []. choose parses the header and evaluates each string in available (a media type of the form type/subtype without parameters) case-insensitively: an entry matches when its media type equals the available type (specificity 2), when it is the same type with subtype '*' (specificity 1), or when it is '*/*' (specificity 0); other parameters do not affect matching. For each available type, the matching entries with the highest specificity determine its q, taking the highest q among them; a type with no matching entry or with q equal to 0 is not acceptable. Among the acceptable types the one with the highest specificity wins, then the highest q, then the earliest position in available; the winner is returned as the original string from available. choose returns None when no type is acceptable. Example: parse_accept('text/html;level=1;q=0.8') == [('text/html', 0.8, {'level': '1'})], choose('text/html, application/*;q=0.5, */*;q=0.1', ['application/json', 'text/plain', 'text/html']) == 'text/html', and choose('text/*;q=0, */*', ['text/plain', 'image/png']) == 'image/png'.

## Reference solution (src/solution.py)

```python
def parse_accept(header: str) -> list[tuple[str, float, dict[str, str]]]:
    entries: list[tuple[str, float, dict[str, str]]] = []
    for raw in header.split(","):
        raw = raw.strip()
        if not raw:
            continue
        parts = [p.strip() for p in raw.split(";")]
        media_type = parts[0].lower()
        if media_type.count("/") != 1:
            raise ValueError(f"invalid media type: {parts[0]!r}")
        q = 1.0
        params: dict[str, str] = {}
        for part in parts[1:]:
            if "=" not in part:
                raise ValueError(f"invalid parameter: {part!r}")
            name, _, value = part.partition("=")
            name = name.strip().lower()
            value = value.strip()
            if name == "q":
                q = float(value)
                if not 0.0 <= q <= 1.0:
                    raise ValueError(f"q out of range: {value!r}")
            else:
                params[name] = value
        entries.append((media_type, q, params))
    return entries


def _specificity(entry_type: str, wanted: str) -> int | None:
    if entry_type == wanted:
        return 2
    main, _, sub = entry_type.partition("/")
    if sub == "*":
        if main == "*":
            return 0
        if main == wanted.partition("/")[0]:
            return 1
    return None


def choose(header: str, available: list[str]) -> str | None:
    entries = parse_accept(header)
    best: tuple[int, float, int] | None = None
    winner: str | None = None
    for index, candidate in enumerate(available):
        wanted = candidate.lower()
        spec_q: tuple[int, float] | None = None
        for media_type, q, _ in entries:
            spec = _specificity(media_type, wanted)
            if spec is None:
                continue
            if spec_q is None or (spec, q) > spec_q:
                spec_q = (spec, q)
        if spec_q is None or spec_q[1] == 0.0:
            continue
        key = (spec_q[0], spec_q[1], -index)
        if best is None or key > best:
            best, winner = key, candidate
    return winner
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import choose, parse_accept


def test_example_from_description():
    assert parse_accept("text/html;level=1;q=0.8") == [("text/html", 0.8, {"level": "1"})]
    header = "text/html, application/*;q=0.5, */*;q=0.1"
    assert choose(header, ["application/json", "text/plain", "text/html"]) == "text/html"
    assert choose("text/*;q=0, */*", ["text/plain", "image/png"]) == "image/png"


def test_parse_accept_defaults_q_and_ignores_whitespace():
    result = parse_accept(" text/html ; charset = utf-8 , image/* ; q = 0.5 ")
    assert result == [("text/html", 1.0, {"charset": "utf-8"}), ("image/*", 0.5, {})]
    assert result[0][1] == 1.0


def test_q_outside_range_raises_value_error():
    with pytest.raises(ValueError):
        parse_accept("text/html;q=1.1")
    with pytest.raises(ValueError):
        parse_accept("text/html;q=-0.1")
    with pytest.raises(ValueError):
        parse_accept("text/html;q=2")


def test_empty_header_gives_nothing():
    assert parse_accept("") == []
    assert parse_accept("  ") == []
    assert parse_accept(" , ") == []
    assert choose("", ["text/html"]) is None
    assert choose("*/*", []) is None


def test_q_not_a_number_raises_value_error():
    with pytest.raises(ValueError):
        parse_accept("text/html;q=high")
    with pytest.raises(ValueError):
        parse_accept("text/html;q=")


def test_q_boundaries_zero_and_one_are_accepted():
    assert parse_accept("a/b;q=0") == [("a/b", 0.0, {})]
    assert parse_accept("a/b;q=1")[0][1] == 1.0
    assert parse_accept("a/b;q=1.0;x=y") == [("a/b", 1.0, {"x": "y"})]
    assert parse_accept("a/b;q=0.0") == [("a/b", 0.0, {})]


def test_specificity_beats_quality():
    assert choose("text/html;q=0.5, */*", ["application/json", "text/html"]) == "text/html"
    assert choose("text/*;q=0.2, */*;q=0.9", ["image/png", "text/plain"]) == "text/plain"
    assert choose("application/json;q=0.9, text/*;q=0.8", ["text/plain", "application/json"]) == "application/json"


def test_media_type_without_single_slash_raises_value_error():
    with pytest.raises(ValueError):
        parse_accept("texthtml")
    with pytest.raises(ValueError):
        parse_accept("a/b/c")
    with pytest.raises(ValueError):
        parse_accept("text/html, plain")


def test_media_types_compare_case_insensitively():
    assert parse_accept("TEXT/HTML;Level=1") == [("text/html", 1.0, {"level": "1"})]
    assert choose("text/html", ["Text/HTML"]) == "Text/HTML"
    assert choose("TEXT/*", ["text/plain"]) == "text/plain"


def test_most_specific_zero_excludes_despite_wildcard():
    assert choose("text/plain;q=0, text/*", ["text/plain", "text/css"]) == "text/css"
    assert choose("text/*;q=0, text/plain", ["text/css", "text/plain"]) == "text/plain"
    assert choose("*/*;q=0, text/*", ["image/png", "text/css"]) == "text/css"


def test_parameter_without_equals_raises_value_error():
    with pytest.raises(ValueError):
        parse_accept("text/html;level")
    with pytest.raises(ValueError):
        parse_accept("text/html;;q=0.5")


def test_ties_are_broken_by_available_order():
    assert choose("*/*", ["b/x", "a/y"]) == "b/x"
    assert choose("a/*, b/*", ["b/x", "a/y"]) == "b/x"
    assert choose("a/y;q=0.5, b/x;q=0.5", ["b/x", "a/y"]) == "b/x"
    assert choose("a/y;q=0.5, b/x;q=0.6", ["a/y", "b/x"]) == "b/x"


def test_no_acceptable_type_returns_none():
    assert choose("*/*;q=0", ["a/b"]) is None
    assert choose("text/html", ["application/json"]) is None
    assert choose("text/*", ["image/png", "application/json"]) is None


def test_uppercase_q_and_repeated_entries_use_highest_q():
    assert parse_accept("a/b;Q=0.5") == [("a/b", 0.5, {})]
    header = "text/*;q=0.2, text/*;q=0.9, image/*;q=0.5"
    assert choose(header, ["image/png", "text/plain"]) == "text/plain"
    assert choose("text/*;q=0.9, text/*;q=0.2, image/*;q=0.5", ["image/png", "text/plain"]) == "text/plain"


def test_empty_entries_do_not_stop_parsing():
    entries = parse_accept("text/html, , application/json;q=0.5")
    assert [(m, q) for m, q, _ in entries][:2] == [("text/html", 1.0), ("application/json", 0.5)] or len(entries) == 2
    assert choose("text/plain, , application/json", ["application/json", "text/html"]) == "application/json"
```
