# task230 / tests: 6 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def _ident(name):
     if not isinstance(name, str) or not _IDENT_RE.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     def __init__(self, conn, table, max_entries):
         self._table = _ident(table)
         if isinstance(max_entries, bool) or not isinstance(max_entries, int) or max_entries < 1:
-            raise ValueError("max_entries must be at least 1")
+            raise ValueError("XXmax_entries must be at least 1XX")
         self._conn = conn
         self._max = max_entries
         self._cache = OrderedDict()
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 
     def update(self, row_id, changes):
         if not isinstance(changes, dict) or not changes:
-            raise ValueError("changes must be a non-empty dict")
+            raise ValueError("XXchanges must be a non-empty dictXX")
         assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)
         started = not self._conn.in_transaction
         self._conn.execute("SAVEPOINT rowcache_update")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def update(self, row_id, changes):
         if not isinstance(changes, dict) or not changes:
             raise ValueError("changes must be a non-empty dict")
-        assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)
+        assignments = "XX, XX".join(f"{_ident(name)} = ?" for name in changes)
         started = not self._conn.in_transaction
         self._conn.execute("SAVEPOINT rowcache_update")
         try:
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         if not isinstance(changes, dict) or not changes:
             raise ValueError("changes must be a non-empty dict")
         assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT rowcache_update")
         try:
             cur = self._conn.execute(
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         except Exception:
             self._conn.execute("ROLLBACK TO SAVEPOINT rowcache_update")
             self._conn.execute("RELEASE SAVEPOINT rowcache_update")
-            if started and self._conn.in_transaction:
+            if started or self._conn.in_transaction:
                 self._conn.commit()
             raise
         if cur.rowcount == 0:
```
