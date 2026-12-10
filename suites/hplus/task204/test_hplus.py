import pytest

from src.solution import GlyphFactory


def test_rule03_new_attribute_cannot_be_assigned():
    """Rule 3: or new, raises AttributeError"""
    g = GlyphFactory().get("m", "serif", 9)
    with pytest.raises(AttributeError):
        g.weight = 700
    with pytest.raises(AttributeError):
        g.kerning = None


def test_rule05_width_class_f_doubles_the_size():
    """Rule 5: or 'F'"""
    f = GlyphFactory()
    # U+FF11 fullwidth digit one, U+FF01 fullwidth exclamation mark, U+FFE5 fullwidth yen sign
    assert f.get("１", "mono", 5).width() == 10
    assert f.get("！", "mono", 8).width() == 16
    assert f.get("￥", "sans", 3).width() == 6


def test_rule07_width_class_n_keeps_the_size():
    """Rule 7: size * 1 for every other width class (including [...] 'N'"""
    f = GlyphFactory()
    # U+00A9 copyright sign, U+05D0 Hebrew letter alef, U+0E01 Thai character ko kai
    assert f.get("©", "mono", 11).width() == 11
    assert f.get("א", "mono", 6).width() == 6
    assert f.get("ก", "sans", 20).width() == 20


def test_rule09_width_class_h_keeps_the_size():
    """Rule 9: and 'H')"""
    f = GlyphFactory()
    # U+FF71 halfwidth katakana letter a, U+FF76 halfwidth katakana letter ka, U+20A9 won sign
    assert f.get("ｱ", "mono", 10).width() == 10
    assert f.get("ｶ", "mono", 7).width() == 7
    assert f.get("₩", "sans", 16).width() == 16


def test_rule11_second_font_gets_a_new_glyph():
    """Rule 11: the same (char, font"""
    f = GlyphFactory()
    plain = f.get("w", "sans", 14)
    bold = f.get("w", "sans-bold", 14)
    assert plain is not bold
    assert f.get("7", "mono", 9) is not f.get("7", "serif", 9)


def test_rule12_second_size_gets_a_new_glyph():
    """Rule 12: size) key"""
    f = GlyphFactory()
    small = f.get("w", "sans", 14)
    large = f.get("w", "sans", 28)
    assert small is not large
    assert f.get("7", "mono", 1) is not f.get("7", "mono", 2)


def test_rule14_count_cannot_be_changed_by_assignment():
    """Rule 14: The read only property"""
    f = GlyphFactory()
    f.get("a", "mono", 12)
    try:
        f.count = 7
    except Exception:
        pass
    assert f.count == 1


def test_rule18_longer_string_raises_value_error():
    """Rule 18: a longer string [...] raises ValueError"""
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get("xyz", "mono", 12)
    with pytest.raises(ValueError):
        f.get("漢字", "serif", 8)


def test_rule19_non_string_char_raises_value_error():
    """Rule 19: or a non string value raises ValueError"""
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get(None, "mono", 12)
    with pytest.raises(ValueError):
        f.get(b"a", "mono", 12)
    with pytest.raises(ValueError):
        f.get(["a"], "mono", 12)
