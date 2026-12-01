def contingency(rows: list) -> dict:
    if not isinstance(rows, list):
        raise TypeError("rows must be a list of pairs")
    for pair in rows:
        if (not isinstance(pair, tuple) or len(pair) != 2
                or not all(isinstance(x, str) for x in pair)):
            raise TypeError("each row must be a (row_category, column_category) pair of str")
    if not rows:
        raise ValueError("rows must not be empty")
    row_cats = sorted({r for r, _ in rows})
    col_cats = sorted({c for _, c in rows})
    table = {r: {c: 0 for c in col_cats} for r in row_cats}
    for r, c in rows:
        table[r][c] += 1
    row_totals = {r: sum(table[r].values()) for r in row_cats}
    col_totals = {c: sum(table[r][c] for r in row_cats) for c in col_cats}
    return {
        "rows": row_cats,
        "cols": col_cats,
        "table": table,
        "row_totals": row_totals,
        "col_totals": col_totals,
        "total": len(rows),
    }


def chi_square(table: dict) -> tuple:
    row_cats, col_cats, counts = table["rows"], table["cols"], table["table"]
    if len(row_cats) < 2 or len(col_cats) < 2:
        raise ValueError("chi-square needs at least two rows and two columns")
    row_totals = {r: sum(counts[r][c] for c in col_cats) for r in row_cats}
    col_totals = {c: sum(counts[r][c] for r in row_cats) for c in col_cats}
    total = sum(row_totals.values())
    if any(v <= 0 for v in row_totals.values()) or any(v <= 0 for v in col_totals.values()):
        raise ValueError("every expected count must be positive")
    statistic = 0.0
    for r in row_cats:
        for c in col_cats:
            expected = row_totals[r] * col_totals[c] / total
            statistic += (counts[r][c] - expected) ** 2 / expected
    return statistic, (len(row_cats) - 1) * (len(col_cats) - 1)
