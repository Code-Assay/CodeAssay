import pytest

from src.solution import Glyph, GlyphFactory


def test_worked_example():
    f = GlyphFactory()
    a = f.get("a", "mono", 12)
    b = f.get("a", "mono", 12)
    assert a is b
    assert f.count == 1
    assert a.width() == 12
    assert f.get("漢", "mono", 12).width() == 24
    assert f.count == 2


def test_count_starts_at_zero():
    assert GlyphFactory().count == 0


def test_empty_char_raises_and_creates_nothing():
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get("", "mono", 12)
    assert f.count == 0


def test_glyph_is_frozen():
    g = GlyphFactory().get("a", "mono", 12)
    with pytest.raises(AttributeError):
        g.size = 99
    assert g.size == 12


def test_ambiguous_and_narrow_characters_use_single_width():
    f = GlyphFactory()
    assert f.get("é", "mono", 9).width() == 9
    assert f.get("A", "mono", 9).width() == 9
    assert f.get(" ", "mono", 9).width() == 9


def test_many_gets_reuse_single_glyph():
    f = GlyphFactory()
    first = f.get("x", "mono", 5)
    for _ in range(100):
        assert f.get("x", "mono", 5) is first
    assert f.count == 1
