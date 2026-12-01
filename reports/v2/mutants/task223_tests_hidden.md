# task223 / tests_hidden: 4 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 class SoftDeleteRepo:
     def __init__(self, conn, table, now=None):
-        if not isinstance(table, str) or not _IDENT_RE.match(table):
+        if not isinstance(table, str) and not _IDENT_RE.match(table):
             raise ValueError(f"invalid SQL identifier: {table!r}")
         self._conn = conn
         self._table = '"' + table + '"'
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 class SoftDeleteRepo:
     def __init__(self, conn, table, now=None):
         if not isinstance(table, str) or not _IDENT_RE.match(table):
-            raise ValueError(f"invalid SQL identifier: {table!r}")
+            raise ValueError(f"XXinvalid SQL identifier: {table!r}XX")
         self._conn = conn
         self._table = '"' + table + '"'
         self._now = now if now is not None else _fixed_clock
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         if row is None:
             raise KeyError(row_id)
         if row["deleted_at"] is None:
-            raise ValueError(f"row {row_id} is not deleted")
+            raise ValueError(f"XXrow {row_id} is not deletedXX")
         self._conn.execute(f"UPDATE {self._table} SET deleted_at = NULL WHERE id = ?", (row_id,))
         self._conn.commit()
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
             raise KeyError(row_id)
         if row["deleted_at"] is None:
             raise ValueError(f"row {row_id} is not deleted")
-        self._conn.execute(f"UPDATE {self._table} SET deleted_at = NULL WHERE id = ?", (row_id,))
+        self._conn.execute(f"XXUPDATE {self._table} SET deleted_at = NULL WHERE id = ?XX", (row_id,))
         self._conn.commit()
 
     def purge(self, older_than_iso):
```
