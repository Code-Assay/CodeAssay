def _render(value, max_width) -> str:
    if value is None:
        text = ""
    elif isinstance(value, float):
        text = repr(value)
    else:
        text = str(value)
    if max_width is not None and len(text) > max_width:
        text = text[:max_width - 1] + "…"
    return text


def _numeric(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def format_table(rows: list, headers=None, max_width=None) -> str:
    if max_width is not None and (isinstance(max_width, bool) or not isinstance(max_width, int) or max_width < 2):
        raise ValueError("max_width must be an int >= 2")
    if not rows and headers is None:
        return ""
    if headers is None and not isinstance(rows[0], list):
        raise ValueError("rows must be lists of equal length")
    ncols = len(headers) if headers is not None else len(rows[0])
    for row in rows:
        if not isinstance(row, list) or len(row) != ncols:
            raise ValueError("rows must be lists of equal length")
    rendered = [[_render(cell, max_width) for cell in row] for row in rows]
    header_cells = [_render(h, max_width) for h in headers] if headers is not None else None
    widths = [0] * ncols
    for line in rendered + ([header_cells] if header_cells else []):
        for i, cell in enumerate(line):
            widths[i] = max(widths[i], len(cell))
    lines = []
    if header_cells is not None:
        lines.append("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(header_cells)))
        lines.append("  ".join("-" * w for w in widths))
    for row, cells in zip(rows, rendered):
        parts = []
        for i, (value, cell) in enumerate(zip(row, cells)):
            parts.append(cell.rjust(widths[i]) if _numeric(value) else cell.ljust(widths[i]))
        lines.append("  ".join(parts))
    return "\n".join(line.rstrip() for line in lines)
