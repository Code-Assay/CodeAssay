# task349 / tests: 6 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _q(name) -> str:
     if not isinstance(name, str) or not _IDENT.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 def upsert_rows(conn, table: str, key_columns: list, rows: list) -> dict:
     t = _q(table)
     if not key_columns:
-        raise ValueError("key_columns must not be empty")
+        raise ValueError("XXkey_columns must not be emptyXX")
     keys = [_q(k) for k in key_columns]
     result = {"inserted": 0, "updated": 0, "unchanged": 0, "errors": []}
     if not rows:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     t = _q(table)
     if not key_columns:
         raise ValueError("key_columns must not be empty")
-    keys = [_q(k) for k in key_columns]
+    keys = None
     result = {"inserted": 0, "updated": 0, "unchanged": 0, "errors": []}
     if not rows:
         return result
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     columns = None
     for row in rows:
         if not isinstance(row, dict):
-            raise ValueError("rows must be dicts")
+            raise ValueError("XXrows must be dictsXX")
         names = set(row)
         if columns is None:
             columns = list(row)
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
             for c in columns:
                 _q(c)
         elif names != set(columns):
-            raise ValueError("all rows must have the same keys")
+            raise ValueError("XXall rows must have the same keysXX")
     if not set(key_columns) <= set(columns):
         raise ValueError("every key column must be present in the rows")
     non_keys = [c for c in columns if c not in key_columns]
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         elif names != set(columns):
             raise ValueError("all rows must have the same keys")
     if not set(key_columns) <= set(columns):
-        raise ValueError("every key column must be present in the rows")
+        raise ValueError("XXevery key column must be present in the rowsXX")
     non_keys = [c for c in columns if c not in key_columns]
     where = " AND ".join(f"{_q(k)} IS ?" for k in key_columns)
     select = (", ".join(_q(c) for c in non_keys) or "1")
```
