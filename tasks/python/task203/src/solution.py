from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class ReportRenderer(ABC):
    """Template method: render() fixes the algorithm, subclasses fill the hooks."""

    def render(self, rows: list[dict]) -> str:
        columns = sorted({key for row in rows for key in row})
        lines = [self.header(columns)]
        for row in rows:
            lines.append(self.format_row(row, columns))
        footer = self.footer(len(rows))
        if footer is not None:
            lines.append(footer)
        return "\n".join(lines)

    @abstractmethod
    def header(self, columns: list[str]) -> str:
        """Return the first line of the report."""

    @abstractmethod
    def format_row(self, row: dict, columns: list[str]) -> str:
        """Return one line for a row."""

    @abstractmethod
    def footer(self, count: int) -> Optional[str]:
        """Return the last line, or None to omit it."""


class TextReport(ReportRenderer):
    def header(self, columns: list[str]) -> str:
        return "REPORT"

    def format_row(self, row: dict, columns: list[str]) -> str:
        return "; ".join(f"{key}={row[key]}" for key in sorted(row))

    def footer(self, count: int) -> Optional[str]:
        return f"{count} rows"


class CsvReport(ReportRenderer):
    def header(self, columns: list[str]) -> str:
        return ",".join(columns)

    def format_row(self, row: dict, columns: list[str]) -> str:
        return ",".join(str(row[key]) if key in row else "" for key in columns)

    def footer(self, count: int) -> Optional[str]:
        return None
