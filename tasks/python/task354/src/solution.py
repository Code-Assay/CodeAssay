import re

_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _check(name) -> str:
    if not isinstance(name, str) or not _IDENT.match(name):
        raise ValueError(f"invalid SQL identifier: {name!r}")
    return name


def _q(name: str) -> str:
    return '"' + _check(name) + '"'


def _tables(conn) -> list:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
    return [_check(r[0]) for r in rows if not r[0].startswith("sqlite_")]


def _describe_table(conn, table: str) -> dict:
    columns = [(r[1], r[2], bool(r[3]), r[4], r[5]) for r in conn.execute(f"PRAGMA table_info({_q(table)})")]
    indexes = []
    for row in conn.execute(f"PRAGMA index_list({_q(table)})"):
        name, unique = _check(row[1]), bool(row[2])
        cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
        indexes.append((name, unique, cols))
    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
    return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}


def describe_schema(conn) -> dict:
    return {table: _describe_table(conn, table) for table in _tables(conn)}


def diff_schema(conn_a, conn_b) -> dict:
    a, b = describe_schema(conn_a), describe_schema(conn_b)
    return {
        "added_tables": sorted(t for t in b if t not in a),
        "removed_tables": sorted(t for t in a if t not in b),
        "changed_tables": sorted(t for t in a if t in b and a[t] != b[t]),
    }


def to_markdown(schema: dict) -> str:
    blocks = []
    for table, info in schema.items():
        lines = [f"## {table}"]
        for name, type_, notnull, default, pk in info["columns"]:
            line = f"- {name} {type_}"
            if notnull:
                line += " NOT NULL"
            if pk:
                line += " PRIMARY KEY"
            if default is not None:
                line += f" DEFAULT {default}"
            lines.append(line)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)
