import hashlib


class ChecksumMismatch(RuntimeError):
    """A recorded migration's sql no longer matches its stored checksum."""


def _checksum(sql: str) -> str:
    return hashlib.sha256(sql.encode("utf-8")).hexdigest()


class MigrationRunner:
    def __init__(self, conn, migrations: list) -> None:
        seen = set()
        for item in migrations:
            if (not isinstance(item, tuple) or len(item) != 2 or not isinstance(item[0], str)
                    or not isinstance(item[1], str) or not item[0]):
                raise ValueError("each migration must be a (name, sql) pair of non-empty str")
            if item[0] in seen:
                raise ValueError(f"duplicate migration name {item[0]!r}")
            seen.add(item[0])
        self._conn = conn
        self._migrations = list(migrations)
        conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations "
                     "(name TEXT PRIMARY KEY, checksum TEXT NOT NULL, applied_at INTEGER NOT NULL)")
        conn.commit()

    def _recorded(self) -> dict:
        rows = self._conn.execute("SELECT name, checksum, applied_at FROM schema_migrations").fetchall()
        return {name: (checksum, applied_at) for name, checksum, applied_at in rows}

    def apply(self, now: int) -> list:
        recorded = self._recorded()
        for name, sql in self._migrations:
            if name in recorded and recorded[name][0] != _checksum(sql):
                raise ChecksumMismatch(name)
        applied = []
        for name, sql in self._migrations:
            if name in recorded:
                continue
            try:
                # executescript commits any open transaction first, so the BEGIN
                # must be part of the script itself; the ledger insert then joins
                # that open transaction and commit() closes it.
                self._conn.executescript("BEGIN;\n" + sql)
                self._conn.execute("INSERT INTO schema_migrations VALUES (?, ?, ?)", (name, _checksum(sql), now))
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise
            applied.append(name)
        return applied

    def pending(self) -> list:
        recorded = self._recorded()
        return [name for name, _ in self._migrations if name not in recorded]

    def status(self) -> list:
        recorded = self._recorded()
        return [(name, name in recorded) for name, _ in self._migrations]

    def applied_at(self, name: str) -> int:
        recorded = self._recorded()
        if name not in recorded:
            raise KeyError(name)
        return recorded[name][1]
