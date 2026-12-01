# task204: Flyweight Glyph Factory

## Description

Implement the Flyweight pattern for text glyphs. Glyph is an immutable object with the attributes char: str, font: str, and size: int; assigning to any attribute of a Glyph, existing or new, raises AttributeError. Glyph.width() -> int returns size * 2 when unicodedata.east_asian_width(char) is 'W' or 'F' and size * 1 for every other width class (including 'A', 'N', 'Na', and 'H'). GlyphFactory() is a factory whose get(char: str, font: str, size: int) -> Glyph returns the same Glyph object (identity, not just equality) for every call with the same (char, font, size) key and a new Glyph the first time a key is seen. The read only property count -> int is the number of distinct Glyph objects the factory has created so far and starts at 0. char must be a str of length exactly 1; the empty string, a longer string, or a non string value raises ValueError and creates nothing. For example, f = GlyphFactory(); a = f.get('a', 'mono', 12); b = f.get('a', 'mono', 12); a is b; f.count == 1; a.width() == 12; f.get('漢', 'mono', 12).width() == 24; f.count == 2.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Glyph:
    char: str
    font: str
    size: int

    def width(self) -> int:
        wide = unicodedata.east_asian_width(self.char) in ("W", "F")
        return self.size * (2 if wide else 1)


class GlyphFactory:
    def __init__(self) -> None:
        self._pool: dict[tuple[str, str, int], Glyph] = {}

    def get(self, char: str, font: str, size: int) -> Glyph:
        if not isinstance(char, str) or len(char) != 1:
            raise ValueError("char must be exactly one character")
        key = (char, font, size)
        glyph = self._pool.get(key)
        if glyph is None:
            glyph = Glyph(char, font, size)
            self._pool[key] = glyph
        return glyph

    @property
    def count(self) -> int:
        return len(self._pool)
```

## Full test suite (tests/test_solution.py)

```python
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


def test_different_size_is_a_different_glyph():
    f = GlyphFactory()
    small = f.get("a", "mono", 10)
    big = f.get("a", "mono", 11)
    assert small is not big
    assert f.count == 2
    assert small.width() == 10
    assert big.width() == 11


def test_count_starts_at_zero():
    assert GlyphFactory().count == 0


def test_different_font_is_a_different_glyph():
    f = GlyphFactory()
    m = f.get("q", "mono", 8)
    s = f.get("q", "serif", 8)
    assert m is not s
    assert f.count == 2
    assert f.get("q", "serif", 8) is s
    assert f.count == 2


def test_empty_char_raises_and_creates_nothing():
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get("", "mono", 12)
    assert f.count == 0


def test_two_char_string_raises():
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get("ab", "mono", 12)
    assert f.count == 0


def test_glyph_is_frozen():
    g = GlyphFactory().get("a", "mono", 12)
    with pytest.raises(AttributeError):
        g.size = 99
    assert g.size == 12


def test_fullwidth_character_doubles_width():
    g = GlyphFactory().get("Ａ", "mono", 7)
    assert g.width() == 14


def test_ambiguous_and_narrow_characters_use_single_width():
    f = GlyphFactory()
    assert f.get("é", "mono", 9).width() == 9
    assert f.get("A", "mono", 9).width() == 9
    assert f.get(" ", "mono", 9).width() == 9


def test_glyph_exposes_attributes():
    g = GlyphFactory().get("z", "sans", 3)
    assert isinstance(g, Glyph)
    assert (g.char, g.font, g.size) == ("z", "sans", 3)


def test_many_gets_reuse_single_glyph():
    f = GlyphFactory()
    first = f.get("x", "mono", 5)
    for _ in range(100):
        assert f.get("x", "mono", 5) is first
    assert f.count == 1


def test_non_string_char_raises_and_new_attribute_rejected():
    f = GlyphFactory()
    with pytest.raises(ValueError):
        f.get(5, "mono", 12)
    g = f.get("k", "mono", 12)
    with pytest.raises(AttributeError):
        g.color = "red"
```
