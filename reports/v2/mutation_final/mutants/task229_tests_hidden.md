# task229 / tests_hidden: 5 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _ident(name):
     if not isinstance(name, str) or not _IDENT_RE.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 def insert_batch(conn, table, columns, rows, on_error="skip"):
     table_sql = _ident(table)
     if not columns:
-        raise ValueError("columns must not be empty")
+        raise ValueError("XXcolumns must not be emptyXX")
     column_sql = ", ".join(_ident(c) for c in columns)
     if on_error not in ("skip", "abort"):
         raise ValueError(f"unknown on_error mode: {on_error!r}")
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         raise ValueError("columns must not be empty")
     column_sql = ", ".join(_ident(c) for c in columns)
     if on_error not in ("skip", "abort"):
-        raise ValueError(f"unknown on_error mode: {on_error!r}")
+        raise ValueError(f"XXunknown on_error mode: {on_error!r}XX")
     rows = [tuple(r) for r in rows]
     for index, row in enumerate(rows):
         if len(row) != len(columns):
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     rows = [tuple(r) for r in rows]
     for index, row in enumerate(rows):
         if len(row) != len(columns):
-            raise ValueError(f"row {index} has {len(row)} values, expected {len(columns)}")
+            raise ValueError(f"XXrow {index} has {len(row)} values, expected {len(columns)}XX")
 
     placeholders = ", ".join("?" for _ in columns)
     sql = f"INSERT INTO {table_sql} ({column_sql}) VALUES ({placeholders})"
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     sql = f"INSERT INTO {table_sql} ({column_sql}) VALUES ({placeholders})"
     result = {"inserted": 0, "failed": []}
 
-    started = not conn.in_transaction
+    started = None
     if started:
         conn.execute("BEGIN")
     conn.execute("SAVEPOINT batch_outer")
```
