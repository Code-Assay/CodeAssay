from typing import Any

_FUNCS = ("sum", "count", "mean", "min", "max")


def _aggregate(aggfunc: str, cell: list) -> Any:
    if aggfunc == "sum":
        return sum(cell)
    if aggfunc == "count":
        return len(cell)
    if aggfunc == "mean":
        return sum(cell) / len(cell)
    if aggfunc == "min":
        return min(cell)
    return max(cell)


def pivot(rows: list[dict], index: str, columns: str, values: str,
          aggfunc: str = "sum", fill=None) -> dict[str, dict[str, Any]]:
    """Group rows by index and columns fields and aggregate the values field."""
    if aggfunc not in _FUNCS:
        raise ValueError(f"unknown aggfunc {aggfunc!r}")
    cells: dict[tuple, list] = {}
    row_keys: set = set()
    col_keys: set = set()
    for record in rows:
        if index not in record or columns not in record:
            continue
        key = (record[index], record[columns])
        row_keys.add(key[0])
        col_keys.add(key[1])
        cell = cells.setdefault(key, [])
        if aggfunc == "count":
            cell.append(1)
        elif values in record:
            value = record[values]
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("values must be int or float for numeric aggfunc")
            cell.append(value)
    result: dict = {}
    for r in sorted(row_keys):
        result[r] = {}
        for c in sorted(col_keys):
            cell = cells.get((r, c), [])
            result[r][c] = _aggregate(aggfunc, cell) if cell else fill
    return result


def to_table(pivoted: dict[str, dict[str, Any]]) -> list[list]:
    """Render a pivot result as a header row plus one row per index key."""
    cols: list = sorted({c for inner in pivoted.values() for c in inner})
    table: list[list] = [["index", *cols]]
    for r, inner in pivoted.items():
        table.append([r, *[inner.get(c) for c in cols]])
    return table
