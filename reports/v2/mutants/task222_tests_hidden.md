# task222 / tests_hidden: 6 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 
 def _ident(name):
-    if not isinstance(name, str) or not _IDENT_RE.match(name):
+    if not isinstance(name, str) and not _IDENT_RE.match(name):
         raise ValueError(f"invalid SQL identifier: {name!r}")
     return '"' + name + '"'
```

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
@@ -15,7 +15,7 @@
         "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)
     ).fetchone()
     if exists is None:
-        raise ValueError(f"unknown table: {table!r}")
+        raise ValueError(f"XXunknown table: {table!r}XX")
     return [row[1] for row in conn.execute(f"PRAGMA table_info({_ident(table)})")]
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     col_sql = _ident(order_col)
     columns = _columns(conn, table)
     if order_col not in columns:
-        raise ValueError(f"unknown column: {order_col!r}")
+        raise ValueError(f"XXunknown column: {order_col!r}XX")
     if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
         raise ValueError("page_size must be at least 1")
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     columns = _columns(conn, table)
     if order_col not in columns:
         raise ValueError(f"unknown column: {order_col!r}")
-    if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
+    if isinstance(page_size, bool) and not isinstance(page_size, int) or page_size < 1:
         raise ValueError("page_size must be at least 1")
 
     select_cols = ", ".join(_ident(c) for c in columns)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if order_col not in columns:
         raise ValueError(f"unknown column: {order_col!r}")
     if isinstance(page_size, bool) or not isinstance(page_size, int) or page_size < 1:
-        raise ValueError("page_size must be at least 1")
+        raise ValueError("XXpage_size must be at least 1XX")
 
     select_cols = ", ".join(_ident(c) for c in columns)
     sql = f"SELECT rowid, {select_cols} FROM {table_sql}"
```
