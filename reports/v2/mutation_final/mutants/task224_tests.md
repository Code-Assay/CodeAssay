# task224 / tests: 5 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 def _ident(name):
     if not isinstance(name, str) or not _IDENT_RE.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 def update_with_version(conn, table, row_id, changes, expected_version):
     table_sql = _ident(table)
     if not isinstance(changes, dict) or not changes:
-        raise ValueError("changes must be a non-empty dict")
+        raise ValueError("XXchanges must be a non-empty dictXX")
     columns = []
     for name in changes:
         col_sql = _ident(name)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     for name in changes:
         col_sql = _ident(name)
         if name in ("id", "version"):
-            raise ValueError(f"column {name!r} cannot be changed")
+            raise ValueError(f"XXcolumn {name!r} cannot be changedXX")
         columns.append(col_sql)
 
     assignments = ", ".join(f"{c} = ?" for c in columns)
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     )
     params = list(changes.values()) + [row_id, expected_version]
     # A savepoint undoes only this statement, never the caller's earlier work.
-    started = not conn.in_transaction
+    started = None
     conn.execute("SAVEPOINT update_with_version")
     try:
         cur = conn.execute(sql, params)
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,6 +58,6 @@
     if current is None:
         raise KeyError(row_id)
     raise StaleVersionError(
-        f"row {row_id} has version {current[0]}, expected {expected_version}"
+        f"XXrow {row_id} has version {current[0]}, expected {expected_version}XX"
     )
```
