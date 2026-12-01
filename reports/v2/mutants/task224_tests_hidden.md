# task224 / tests_hidden: 7 surviving mutants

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

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
 def update_with_version(conn, table, row_id, changes, expected_version):
     table_sql = _ident(table)
-    if not isinstance(changes, dict) or not changes:
+    if not isinstance(changes, dict) and not changes:
         raise ValueError("changes must be a non-empty dict")
     columns = []
     for name in changes:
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

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     columns = []
     for name in changes:
         col_sql = _ident(name)
-        if name in ("id", "version"):
+        if name in ("id", "XXversionXX"):
             raise ValueError(f"column {name!r} cannot be changed")
         columns.append(col_sql)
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

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
             raise ValueError(f"column {name!r} cannot be changed")
         columns.append(col_sql)
 
-    assignments = ", ".join(f"{c} = ?" for c in columns)
+    assignments = "XX, XX".join(f"{c} = ?" for c in columns)
     sql = (
         f"UPDATE {table_sql} SET {assignments}, version = version + 1 "
         "WHERE id = ? AND version = ?"
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,6 +47,6 @@
     if current is None:
         raise KeyError(row_id)
     raise StaleVersionError(
-        f"row {row_id} has version {current[0]}, expected {expected_version}"
+        f"XXrow {row_id} has version {current[0]}, expected {expected_version}XX"
     )
```
