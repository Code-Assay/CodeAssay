import datetime

import pytest

from src.solution import build_sitemap, parse_sitemap

HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
TAIL = "</urlset>\n"


def stripped_lines(text):
    return [line.strip() for line in text.splitlines()]


def test_rule12_lastmod_that_is_not_a_str_raises_value_error():
    """Rule 12: 'lastmod', a str"""
    for bad in (datetime.date(2024, 5, 17), 20240517, b"2024-05-17"):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "lastmod": bad}], "https://x")


def test_rule13_lastmod_in_another_date_form_raises_value_error():
    """Rule 13: of exactly the form YYYY-MM-DD"""
    for bad in ("20240517", "2024-W20-5", "2024-5-17", "17-05-2024", "2024.05.17"):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "lastmod": bad}], "https://x")


def test_rule14_lastmod_that_is_no_calendar_date_raises_value_error():
    """Rule 14: that datetime.date.fromisoformat accepts (ValueError otherwise)"""
    for bad in ("2023-02-29", "2024-04-31", "2024-00-10"):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "lastmod": bad}], "https://x")


def test_rule15_changefreq_outside_the_list_raises_value_error():
    """Rule 15: 'changefreq', one of 'always', 'hourly', 'daily', 'weekly', 'monthly', 'yearly', 'never' [...] (ValueError otherwise)"""
    for bad in ("biweekly", "quarterly", 7):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "changefreq": bad}], "https://x")


def test_rule16_changefreq_in_another_case_or_with_a_space_raises_value_error():
    """Rule 16: 'never' exactly"""
    for bad in ("WEEKLY", "Never", "hOURLY", "daily "):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "changefreq": bad}], "https://x")


def test_rule17_priority_that_is_no_number_raises_value_error():
    """Rule 17: 'priority', an int or float"""
    for bad in ("0.5", [0.5], (0.5,)):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "priority": bad}], "https://x")


def test_rule18_bool_priority_raises_value_error():
    """Rule 18: that is not a bool"""
    for bad in (False, True):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "priority": bad}], "https://x")


def test_rule19_priority_outside_zero_to_one_raises_value_error():
    """Rule 19: from 0.0 to 1.0 inclusive (ValueError otherwise)"""
    for bad in (1.01, 2, -1, -0.001):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a", "priority": bad}], "https://x")


def test_rule21_other_keys_of_an_entry_are_ignored():
    """Rule 21: Other keys are ignored."""
    entries = [
        {"title": "Home", "path": "/k", "lang": "fi", "images": ["a.png"], "id": 7},
        {"path": "/k2", "note": None, "priority": 0.4},
    ]
    assert stripped_lines(build_sitemap(entries, "https://s.io")) == [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        "<url>",
        "<loc>https://s.io/k</loc>",
        "</url>",
        "<url>",
        "<loc>https://s.io/k2</loc>",
        "<priority>0.4</priority>",
        "</url>",
        "</urlset>",
    ]


def test_rule25_url_elements_follow_the_order_of_the_entries():
    """Rule 25: in input order"""
    entries = [{"path": "/m"}, {"path": "/c"}, {"path": "/x"}, {"path": "/a"}]
    text = build_sitemap(entries, "https://s.io")
    locs = [line for line in stripped_lines(text) if line.startswith("<loc>")]
    assert locs == [
        "<loc>https://s.io/m</loc>",
        "<loc>https://s.io/c</loc>",
        "<loc>https://s.io/x</loc>",
        "<loc>https://s.io/a</loc>",
    ]


def test_rule30_children_are_written_in_the_fixed_order():
    """Rule 30: in the order loc, lastmod, changefreq, priority"""
    entry = {"changefreq": "weekly", "priority": 0.8, "path": "/docs", "lastmod": "2023-11-05"}
    lines = stripped_lines(build_sitemap([entry], "https://s.io"))
    assert lines[lines.index("<url>") + 1:lines.index("</url>")] == [
        "<loc>https://s.io/docs</loc>",
        "<lastmod>2023-11-05</lastmod>",
        "<changefreq>weekly</changefreq>",
        "<priority>0.8</priority>",
    ]
    entry = {"priority": 0.2, "lastmod": "2022-01-31", "path": "/p2"}
    lines = stripped_lines(build_sitemap([entry], "https://s.io"))
    assert lines[lines.index("<url>") + 1:lines.index("</url>")] == [
        "<loc>https://s.io/p2</loc>",
        "<lastmod>2022-01-31</lastmod>",
        "<priority>0.2</priority>",
    ]


def test_rule33_ampersand_and_angle_brackets_are_escaped():
    """Rule 33: Every text value is escaped with xml.sax.saxutils.escape."""
    text = build_sitemap([{"path": "/q?x=1&y=2"}, {"path": "/t/<b>"}], "https://s.io")
    assert "<loc>https://s.io/q?x=1&amp;y=2</loc>" in text
    assert "<loc>https://s.io/t/&lt;b&gt;</loc>" in text
    assert "<loc>https://h.test/r&amp;d/p</loc>" in build_sitemap([{"path": "/p"}], "https://h.test/r&d")


def test_rule35_dicts_follow_the_order_of_the_document():
    """Rule 35: in document order"""
    xml = (
        HEAD
        + "  <url>\n    <loc>https://s.io/m</loc>\n  </url>\n"
        + "  <url>\n    <loc>https://s.io/c</loc>\n  </url>\n"
        + "  <url>\n    <loc>https://s.io/x</loc>\n  </url>\n"
        + TAIL
    )
    assert [item["loc"] for item in parse_sitemap(xml)] == ["https://s.io/m", "https://s.io/c", "https://s.io/x"]


def test_rule39_parsed_text_is_unescaped():
    """Rule 39: with text unescaped by the parser"""
    xml = (
        HEAD
        + "  <url>\n    <loc>https://s.io/q?x=1&amp;y=2</loc>\n  </url>\n"
        + "  <url>\n    <loc>https://s.io/t/&lt;b&gt;</loc>\n  </url>\n"
        + TAIL
    )
    assert [item["loc"] for item in parse_sitemap(xml)] == ["https://s.io/q?x=1&y=2", "https://s.io/t/<b>"]
