# task231 / tests: 4 surviving mutants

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

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 def merge_duplicates(conn, table, key_columns, keep="max_id"):
     table_sql = _ident(table)
     if not key_columns:
-        raise ValueError("key_columns must not be empty")
+        raise ValueError("XXkey_columns must not be emptyXX")
     key_sql = ", ".join(_ident(c) for c in key_columns)
     if keep not in ("max_id", "min_id"):
         raise ValueError(f"unknown keep mode: {keep!r}")
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         raise ValueError("key_columns must not be empty")
     key_sql = ", ".join(_ident(c) for c in key_columns)
     if keep not in ("max_id", "min_id"):
-        raise ValueError(f"unknown keep mode: {keep!r}")
+        raise ValueError(f"XXunknown keep mode: {keep!r}XX")
 
     started = not conn.in_transaction
     if started:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if keep not in ("max_id", "min_id"):
         raise ValueError(f"unknown keep mode: {keep!r}")
 
-    started = not conn.in_transaction
+    started = None
     if started:
         conn.execute("BEGIN")
     else:
```
