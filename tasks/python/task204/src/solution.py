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
