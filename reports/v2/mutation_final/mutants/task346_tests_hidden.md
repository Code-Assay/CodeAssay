# task346 / tests_hidden: 22 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def _q(name) -> str:
     if not isinstance(name, str) or not _IDENT.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 def export_table(conn, table: str) -> dict:
     columns = _columns(conn, table)
     if not columns:
-        raise ValueError(f"table {table!r} does not exist")
+        raise ValueError(f"XXtable {table!r} does not existXX")
     select = ", ".join(_q(name) for name, _ in columns)
     rows = [list(r) for r in conn.execute(f"SELECT {select} FROM {_q(table)} ORDER BY rowid")]
     return {"columns": columns, "rows": rows}
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 
 def import_table(conn, table: str, data: dict, mode: str = "append") -> int:
-    if mode not in ("append", "replace", "fail"):
+    if mode not in ("append", "replace", "XXfailXX"):
         raise ValueError(f"unknown mode {mode!r}")
     columns = [(n, t) for n, t in data["columns"]]
     if not columns:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 def import_table(conn, table: str, data: dict, mode: str = "append") -> int:
     if mode not in ("append", "replace", "fail"):
-        raise ValueError(f"unknown mode {mode!r}")
+        raise ValueError(f"XXunknown mode {mode!r}XX")
     columns = [(n, t) for n, t in data["columns"]]
     if not columns:
         raise ValueError("at least one column is required")
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         raise ValueError(f"unknown mode {mode!r}")
     columns = [(n, t) for n, t in data["columns"]]
     if not columns:
-        raise ValueError("at least one column is required")
+        raise ValueError("XXat least one column is requiredXX")
     for n, t in columns:
         _q(n)
         if not isinstance(t, str) or not _TYPE.fullmatch(t):
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     for n, t in columns:
         _q(n)
         if not isinstance(t, str) or not _TYPE.fullmatch(t):
-            raise ValueError(f"invalid declared type: {t!r}")
+            raise ValueError(f"XXinvalid declared type: {t!r}XX")
     rows = data["rows"]
     for row in rows:
         if len(row) != len(columns):
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     rows = data["rows"]
     for row in rows:
         if len(row) != len(columns):
-            raise ValueError("row length does not match the column count")
+            raise ValueError("XXrow length does not match the column countXX")
     qualified = _q(table)
     col_defs = ", ".join(f"{_q(n)} {t}" if t else _q(n) for n, t in columns)
     existing = _columns(conn, table)
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     qualified = _q(table)
     col_defs = ", ".join(f"{_q(n)} {t}" if t else _q(n) for n, t in columns)
     existing = _columns(conn, table)
-    started = not conn.in_transaction
+    started =  conn.in_transaction
     conn.execute("BEGIN" if started else "SAVEPOINT import_table")
     try:
         if not existing:
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     qualified = _q(table)
     col_defs = ", ".join(f"{_q(n)} {t}" if t else _q(n) for n, t in columns)
     existing = _columns(conn, table)
-    started = not conn.in_transaction
+    started = None
     conn.execute("BEGIN" if started else "SAVEPOINT import_table")
     try:
         if not existing:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     col_defs = ", ".join(f"{_q(n)} {t}" if t else _q(n) for n, t in columns)
     existing = _columns(conn, table)
     started = not conn.in_transaction
-    conn.execute("BEGIN" if started else "SAVEPOINT import_table")
+    conn.execute("BEGIN" if started else "XXSAVEPOINT import_tableXX")
     try:
         if not existing:
             conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
         if not existing:
             conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
         elif [n for n, _ in existing] != [n for n, _ in columns]:
-            raise ValueError("existing table columns differ from the data")
+            raise ValueError("XXexisting table columns differ from the dataXX")
         elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
         elif mode == "replace":
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
         elif [n for n, _ in existing] != [n for n, _ in columns]:
             raise ValueError("existing table columns differ from the data")
-        elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
+        elif mode != "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
         elif mode == "replace":
             conn.execute(f"DELETE FROM {qualified}")
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
         elif [n for n, _ in existing] != [n for n, _ in columns]:
             raise ValueError("existing table columns differ from the data")
-        elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
+        elif mode == "XXfailXX" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
         elif mode == "replace":
             conn.execute(f"DELETE FROM {qualified}")
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
         elif [n for n, _ in existing] != [n for n, _ in columns]:
             raise ValueError("existing table columns differ from the data")
-        elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
+        elif mode == "fail" and conn.execute(f"XXSELECT 1 FROM {qualified} LIMIT 1XX").fetchone():
             raise ValueError("table already holds rows")
         elif mode == "replace":
             conn.execute(f"DELETE FROM {qualified}")
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             conn.execute(f"CREATE TABLE {qualified} ({col_defs})")
         elif [n for n, _ in existing] != [n for n, _ in columns]:
             raise ValueError("existing table columns differ from the data")
-        elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
+        elif mode == "fail" or conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
         elif mode == "replace":
             conn.execute(f"DELETE FROM {qualified}")
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         elif [n for n, _ in existing] != [n for n, _ in columns]:
             raise ValueError("existing table columns differ from the data")
         elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
-            raise ValueError("table already holds rows")
+            raise ValueError("XXtable already holds rowsXX")
         elif mode == "replace":
             conn.execute(f"DELETE FROM {qualified}")
         placeholders = ", ".join("?" for _ in columns)
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
             raise ValueError("existing table columns differ from the data")
         elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
-        elif mode == "replace":
+        elif mode != "replace":
             conn.execute(f"DELETE FROM {qualified}")
         placeholders = ", ".join("?" for _ in columns)
         names = ", ".join(_q(n) for n, _ in columns)
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
             raise ValueError("existing table columns differ from the data")
         elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
-        elif mode == "replace":
+        elif mode == "XXreplaceXX":
             conn.execute(f"DELETE FROM {qualified}")
         placeholders = ", ".join("?" for _ in columns)
         names = ", ".join(_q(n) for n, _ in columns)
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         elif mode == "fail" and conn.execute(f"SELECT 1 FROM {qualified} LIMIT 1").fetchone():
             raise ValueError("table already holds rows")
         elif mode == "replace":
-            conn.execute(f"DELETE FROM {qualified}")
+            conn.execute(f"XXDELETE FROM {qualified}XX")
         placeholders = ", ".join("?" for _ in columns)
         names = ", ".join(_q(n) for n, _ in columns)
         conn.executemany(f"INSERT INTO {qualified} ({names}) VALUES ({placeholders})", [tuple(r) for r in rows])
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
         if started:
             conn.commit()
         else:
-            conn.execute("RELEASE SAVEPOINT import_table")
+            conn.execute("XXRELEASE SAVEPOINT import_tableXX")
     except Exception:
         if started:
             conn.rollback()
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         if started:
             conn.rollback()
         else:
-            conn.execute("ROLLBACK TO SAVEPOINT import_table")
+            conn.execute("XXROLLBACK TO SAVEPOINT import_tableXX")
             conn.execute("RELEASE SAVEPOINT import_table")
         raise
     return len(rows)
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             conn.rollback()
         else:
             conn.execute("ROLLBACK TO SAVEPOINT import_table")
-            conn.execute("RELEASE SAVEPOINT import_table")
+            conn.execute("XXRELEASE SAVEPOINT import_tableXX")
         raise
     return len(rows)
```
