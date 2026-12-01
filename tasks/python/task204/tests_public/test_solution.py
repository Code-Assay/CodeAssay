import pytest

from src.solution import Glyph, GlyphFactory


def test_different_size_is_a_different_glyph():
    f = GlyphFactory()
    small = f.get("a", "mono", 10)
    big = f.get("a", "mono", 11)
    assert small is not big
    assert f.count == 2
    assert small.width() == 10
    assert big.width() == 11


def test_different_font_is_a_different_glyph():
    f = GlyphFactory()
    m = f.get("q", "mono", 8)
    s = f.get("q", "serif", 8)
    assert m is not s
    assert f.count == 2
    assert f.get("q", "serif", 8) is s
    assert f.count == 2


def test_two_char_string_raises():
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get("ab", "mono", 12)
    assert f.count == 0


def test_fullwidth_character_doubles_width():
    g = GlyphFactory().get("Ａ", "mono", 7)
    assert g.width() == 14


def test_glyph_exposes_attributes():
    g = GlyphFactory().get("z", "sans", 3)
    assert isinstance(g, Glyph)
    assert (g.char, g.font, g.size) == ("z", "sans", 3)


def test_non_string_char_raises_and_new_attribute_rejected():
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get(5, "mono", 12)
    g = f.get("k", "mono", 12)
    with pytest.raises(AttributeError):
        g.color = "red"
