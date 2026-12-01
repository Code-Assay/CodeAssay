import pytest

from src.solution import build_sitemap, parse_sitemap

HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
TAIL = "</urlset>\n"


def test_example_from_description():
    text = build_sitemap([{"path": "/a", "priority": 0.5}], "https://x")
    assert text == HEAD + "  <url>\n    <loc>https://x/a</loc>\n    <priority>0.5</priority>\n  </url>\n" + TAIL
    assert parse_sitemap(text) == [{"loc": "https://x/a", "priority": 0.5}]


def test_bad_or_duplicate_paths_raise_value_error():
    with pytest.raises(ValueError):
        build_sitemap([{"path": "a"}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"path": "/a"}, {"path": "/a"}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"priority": 0.5}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"path": None}], "https://x")


def test_invalid_base_url_raises_value_error():
    for bad in ("ftp://x", "https://x/", "", "x.com", "Https://x"):
        with pytest.raises(ValueError):
            build_sitemap([{"path": "/a"}], bad)


def test_priority_is_rendered_with_one_decimal():
    text = build_sitemap([{"path": "/a", "priority": 0}, {"path": "/b", "priority": 0.33}, {"path": "/c", "priority": 1.0}], "https://x")
    assert "<priority>0.0</priority>" in text
    assert "<priority>0.3</priority>" in text
    assert "<priority>1.0</priority>" in text
    assert [e["priority"] for e in parse_sitemap(text)] == [0.0, 0.3, 1.0]


def test_entry_count_limit():
    ok = [{"path": f"/{i}"} for i in range(50000)]
    assert len(parse_sitemap(build_sitemap(ok, "https://x"))) == 50000
    with pytest.raises(ValueError):
        build_sitemap(ok + [{"path": "/extra"}], "https://x")


def test_parse_sitemap_rejects_bad_documents():
    with pytest.raises(ValueError):
        parse_sitemap("<urlset")
    with pytest.raises(ValueError):
        parse_sitemap('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><priority>0.5</priority></url></urlset>')
    with pytest.raises(ValueError):
        parse_sitemap("<urlset><url><loc>https://x/a</loc></url></urlset>")
    with pytest.raises(ValueError):
        parse_sitemap('<root xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></root>')


def test_parse_sitemap_returns_only_present_keys():
    xml = HEAD + "  <url>\n    <loc>https://x/only</loc>\n  </url>\n  <url>\n    <loc>https://x/two</loc>\n    <changefreq>never</changefreq>\n  </url>\n" + TAIL
    assert parse_sitemap(xml) == [{"loc": "https://x/only"}, {"loc": "https://x/two", "changefreq": "never"}]


def test_control_characters_in_path_or_base_url_are_rejected():
    with pytest.raises(ValueError):
        build_sitemap([{"path": "/a\x00b"}], "https://x")
    with pytest.raises(ValueError):
        build_sitemap([{"path": "/a"}], "https://x\x01")
    assert "/a\tb" in build_sitemap([{"path": "/a\tb"}], "https://x")
