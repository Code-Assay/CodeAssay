# task383: Sitemap Builder

## Description

Implement build_sitemap(entries: list[dict], base_url: str) -> str and parse_sitemap(xml_text: str) -> list[dict]. build_sitemap renders an XML sitemap. base_url must start with 'http://' or 'https://' and must not end with '/' (ValueError otherwise). base_url and every path must not contain characters that XML forbids, that is control characters below U+0020 other than tab, newline, and carriage return (ValueError otherwise), because saxutils.escape leaves them unchanged. More than 50000 entries raises ValueError. Each entry is a dict with a required 'path' that must be a str starting with '/' (ValueError otherwise); a path that appears twice raises ValueError. Optional keys: 'lastmod', a str of exactly the form YYYY-MM-DD that datetime.date.fromisoformat accepts (ValueError otherwise); 'changefreq', one of 'always', 'hourly', 'daily', 'weekly', 'monthly', 'yearly', 'never' exactly (ValueError otherwise); and 'priority', an int or float that is not a bool, from 0.0 to 1.0 inclusive (ValueError otherwise), rendered with one decimal digit using format(priority, '.1f'). Other keys are ignored. The output starts with the line <?xml version='1.0' encoding='UTF-8'?> (with double quotes around 1.0 and UTF-8), then <urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'> (double quotes around the namespace), then one url element per entry in input order, then </urlset> and a final newline; each url element is written as a line ' <url>' indented by two spaces, then child lines indented by four spaces in the order loc, lastmod, changefreq, priority (only those present), then ' </url>'. loc is base_url followed by the path. Every text value is escaped with xml.sax.saxutils.escape. parse_sitemap parses the same format with xml.etree.ElementTree and returns one dict per url element in document order with the keys 'loc', 'lastmod', 'changefreq', and 'priority' (priority converted with float) for the children that are present, with text unescaped by the parser; it raises ValueError when the text is not well-formed XML, when the root element is not urlset in the sitemap namespace, or when a url element has no loc child. Example: build_sitemap([{'path': '/a', 'priority': 0.5}], 'https://x') returns the seven lines <?xml version='1.0' encoding='UTF-8'?>, <urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>, ' <url>', ' <loc>https://x/a</loc>', ' <priority>0.5</priority>', ' </url>', '</urlset>' each followed by a newline (with double quotes as described), and parse_sitemap of that text returns [{'loc': 'https://x/a', 'priority': 0.5}].

## Reference solution (src/solution.py)

```python
import xml.etree.ElementTree as ET
from datetime import date
from xml.sax.saxutils import escape

_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
_MAX_ENTRIES = 50000


def _xml_safe(text: str) -> bool:
    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)


def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
    path = entry.get("path")
    if not isinstance(path, str) or not path.startswith("/") or not _xml_safe(path):
        raise ValueError(f"path must start with '/' and hold no control characters: {path!r}")
    if path in seen:
        raise ValueError(f"duplicate path: {path!r}")
    seen.add(path)
    fields: list[tuple[str, str]] = []
    if "lastmod" in entry:
        lastmod = entry["lastmod"]
        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
            raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
        date.fromisoformat(lastmod)
        fields.append(("lastmod", lastmod))
    if "changefreq" in entry:
        if entry["changefreq"] not in _CHANGEFREQS:
            raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
        fields.append(("changefreq", entry["changefreq"]))
    if "priority" in entry:
        priority = entry["priority"]
        if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
            raise ValueError(f"priority must be between 0.0 and 1.0: {priority!r}")
        fields.append(("priority", format(priority, ".1f")))
    return fields


def build_sitemap(entries: list[dict], base_url: str) -> str:
    if (not (base_url.startswith("http://") or base_url.startswith("https://")) or base_url.endswith("/")
            or not _xml_safe(base_url)):
        raise ValueError(f"invalid base_url: {base_url!r}")
    if len(entries) > _MAX_ENTRIES:
        raise ValueError("a sitemap may hold at most 50000 entries")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{_NS}">']
    seen: set[str] = set()
    for entry in entries:
        fields = _validate(entry, seen)
        fields.insert(0, ("loc", base_url + entry["path"]))
        lines.append("  <url>")
        lines.extend(f"    <{name}>{escape(value)}</{name}>" for name, value in fields)
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def parse_sitemap(xml_text: str) -> list[dict]:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError("sitemap is not well-formed XML") from exc
    if root.tag != f"{{{_NS}}}urlset":
        raise ValueError("root element must be a sitemap urlset")
    result = []
    for url in root.findall(f"{{{_NS}}}url"):
        loc = url.find(f"{{{_NS}}}loc")
        if loc is None:
            raise ValueError("url element without loc")
        item = {"loc": loc.text or ""}
        for name in ("lastmod", "changefreq", "priority"):
            child = url.find(f"{{{_NS}}}{name}")
            if child is not None:
                item[name] = float(child.text) if name == "priority" else (child.text or "")
        result.append(item)
    return result
```

## Full test suite (tests/test_solution.py)

```python
import pytest

from src.solution import build_sitemap, parse_sitemap

HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
TAIL = "</urlset>\n"


def test_example_from_description():
    text = build_sitemap([{"path": "/a", "priority": 0.5}], "https://x")
    assert text == HEAD + "  <url>\n    <loc>https://x/a</loc>\n    <priority>0.5</priority>\n  </url>\n" + TAIL
    assert parse_sitemap(text) == [{"loc": "https://x/a", "priority": 0.5}]


def test_full_entry_renders_children_in_fixed_order():
    entry = {"priority": 1, "changefreq": "daily", "lastmod": "2024-02-29", "path": "/p", "extra": "ignored"}
    text = build_sitemap([entry], "http://h.org")
    body = "  <url>\n    <loc>http://h.org/p</loc>\n    <lastmod>2024-02-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>1.0</priority>\n  </url>\n"
    assert text == HEAD + body + TAIL
    assert parse_sitemap(text) == [{"loc": "http://h.org/p", "lastmod": "2024-02-29", "changefreq": "daily", "priority": 1.0}]


def test_bad_or_duplicate_paths_raise_value_error():
    with pytest.raises(ValueError):
        build_sitemap([{"path": "a"}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"path": "/a"}, {"path": "/a"}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"priority": 0.5}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"path": None}], "https://x")


def test_no_entries_gives_an_empty_urlset():
    text = build_sitemap([], "https://x")
    assert text == HEAD + TAIL
    assert text.endswith("\n")
    assert parse_sitemap(text) == []


def test_invalid_base_url_raises_value_error():
    for bad in ("ftp://x", "https://x/", "", "x.com", "Https://x"):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a"}], bad)


def test_values_are_escaped_and_round_trip():
    text = build_sitemap([{"path": "/a?b=1&c=<2>"}], "https://x")
    assert "<loc>https://x/a?b=1&amp;c=&lt;2&gt;</loc>" in text
    assert parse_sitemap(text) == [{"loc": "https://x/a?b=1&c=<2>"}]


def test_priority_is_rendered_with_one_decimal():
    text = build_sitemap([{"path": "/a", "priority": 0}, {"path": "/b", "priority": 0.33}, {"path": "/c", "priority": 1.0}], "https://x")
    assert "<priority>0.0</priority>" in text
    assert "<priority>0.3</priority>" in text
    assert "<priority>1.0</priority>" in text
    assert [e["priority"] for e in parse_sitemap(text)] == [0.0, 0.3, 1.0]


def test_priority_out_of_range_or_wrong_type_raises_value_error():
    for bad in (1.1, -0.1, True, "high", None):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "priority": bad}], "https://x")


def test_entry_count_limit():
    ok = [{"path": f"/{i}"} for i in range(50000)]
    assert len(parse_sitemap(build_sitemap(ok, "https://x"))) == 50000
    with pytest.raises(ValueError):
        build_sitemap(ok + [{"path": "/extra"}], "https://x")


def test_invalid_lastmod_and_changefreq_raise_value_error():
    for bad in ("2024-13-01", "2024/01/01", "20240101", "2024-02-30", "2024-1-1", 20240101):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "lastmod": bad}], "https://x")
    for bad in ("sometimes", "Daily", "", None):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "changefreq": bad}], "https://x")


def test_parse_sitemap_rejects_bad_documents():
    with pytest.raises(ValueError):
        parse_sitemap("<urlset")
    with pytest.raises(ValueError):
        parse_sitemap('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><priority>0.5</priority></url></urlset>')
    with pytest.raises(ValueError):
        parse_sitemap("<urlset><url><loc>https://x/a</loc></url></urlset>")
    with pytest.raises(ValueError):
        parse_sitemap('<root xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></root>')


def test_entries_keep_input_order():
    entries = [{"path": "/z"}, {"path": "/a"}, {"path": "/m", "lastmod": "2020-01-01"}]
    text = build_sitemap(entries, "https://x")
    assert [e["loc"] for e in parse_sitemap(text)] == ["https://x/z", "https://x/a", "https://x/m"]
    assert text.index("/z<") < text.index("/a<") < text.index("/m<")


def test_parse_sitemap_returns_only_present_keys():
    xml = HEAD + "  <url>\n    <loc>https://x/only</loc>\n  </url>\n  <url>\n    <loc>https://x/two</loc>\n    <changefreq>never</changefreq>\n  </url>\n" + TAIL
    assert parse_sitemap(xml) == [{"loc": "https://x/only"}, {"loc": "https://x/two", "changefreq": "never"}]


def test_all_changefreq_values_are_accepted():
    values = ["always", "hourly", "daily", "weekly", "monthly", "yearly", "never"]
    entries = [{"path": f"/{v}", "changefreq": v} for v in values]
    parsed = parse_sitemap(build_sitemap(entries, "https://x"))
    assert [e["changefreq"] for e in parsed] == values


def test_control_characters_in_path_or_base_url_are_rejected():
    with pytest.raises(ValueError):
        build_sitemap([{"path": "/a\x00b"}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"path": "/a"}], "https://x\x01")
    assert "/a\tb" in build_sitemap([{"path": "/a\tb"}], "https://x")
```
