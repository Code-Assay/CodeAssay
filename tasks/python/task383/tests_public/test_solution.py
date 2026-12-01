import pytest

from src.solution import build_sitemap, parse_sitemap

HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
TAIL = "</urlset>\n"


def test_full_entry_renders_children_in_fixed_order():
    entry = {"priority": 1, "changefreq": "daily", "lastmod": "2024-02-29", "path": "/p", "extra": "ignored"}
    text = build_sitemap([entry], "http://h.org")
    body = "  <url>\n    <loc>http://h.org/p</loc>\n    <lastmod>2024-02-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>1.0</priority>\n  </url>\n"
    assert text == HEAD + body + TAIL
    assert parse_sitemap(text) == [{"loc": "http://h.org/p", "lastmod": "2024-02-29", "changefreq": "daily", "priority": 1.0}]


def test_no_entries_gives_an_empty_urlset():
    text = build_sitemap([], "https://x")
    assert text == HEAD + TAIL
    assert text.endswith("\n")
    assert parse_sitemap(text) == []


def test_values_are_escaped_and_round_trip():
    text = build_sitemap([{"path": "/a?b=1&c=<2>"}], "https://x")
    assert "<loc>https://x/a?b=1&amp;c=&lt;2&gt;</loc>" in text
    assert parse_sitemap(text) == [{"loc": "https://x/a?b=1&c=<2>"}]


def test_priority_out_of_range_or_wrong_type_raises_value_error():
    for bad in (1.1, -0.1, True, "high", None):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "priority": bad}], "https://x")


def test_invalid_lastmod_and_changefreq_raise_value_error():
    for bad in ("2024-13-01", "2024/01/01", "20240101", "2024-02-30", "2024-1-1", 20240101):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "lastmod": bad}], "https://x")
    for bad in ("sometimes", "Daily", "", None):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "changefreq": bad}], "https://x")


def test_entries_keep_input_order():
    entries = [{"path": "/z"}, {"path": "/a"}, {"path": "/m", "lastmod": "2020-01-01"}]
    text = build_sitemap(entries, "https://x")
    assert [e["loc"] for e in parse_sitemap(text)] == ["https://x/z", "https://x/a", "https://x/m"]
    assert text.index("/z<") < text.index("/a<") < text.index("/m<")


def test_all_changefreq_values_are_accepted():
    values = ["always", "hourly", "daily", "weekly", "monthly", "yearly", "never"]
    entries = [{"path": f"/{v}", "changefreq": v} for v in values]
    parsed = parse_sitemap(build_sitemap(entries, "https://x"))
    assert [e["changefreq"] for e in parsed] == values


def test_spaces_in_paths_are_allowed():
    out = build_sitemap([{"path": "/a b"}], "https://x")
    assert "<loc>https://x/a b</loc>" in out
