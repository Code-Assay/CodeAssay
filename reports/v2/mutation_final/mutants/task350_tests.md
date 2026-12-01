# task350 / tests: 6 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _q(name) -> str:
     if not isinstance(name, str) or not _IDENT.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return '"' + name + '"'
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 def _tables(conn) -> list:
     rows = conn.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
-    return [r[0] for r in rows if not r[0].startswith("sqlite_")]
+    return [r[0] for r in rows if not r[0].startswith("XXsqlite_XX")]
 
 
 def _pk_columns(conn, table: str) -> list:
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         cols = [p[2] for p in parts]
         pks = _pk_columns(conn, ref_table)
         if any(p[3] is None for p in parts) and len(pks) < len(parts):
-            raise ValueError(f"primary key of {ref_table!r} has fewer columns than the foreign key")
+            raise ValueError(f"XXprimary key of {ref_table!r} has fewer columns than the foreign keyXX")
         ref_cols = [p[3] if p[3] is not None else pks[i] for i, p in enumerate(parts)]
         for name in [ref_table] + cols + ref_cols:
             _q(name)
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
 
 def fix_orphans(conn, action: str = "delete") -> int:
     if action not in ("delete", "null"):
-        raise ValueError(f"unknown action {action!r}")
+        raise ValueError(f"XXunknown action {action!r}XX")
     report = check_integrity(conn)
     if action == "null":
         for entry in report:
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -68,7 +68,7 @@
     if action == "null":
         for entry in report:
             info = {row[1]: row[3] for row in conn.execute(f"PRAGMA table_info({_q(entry['table'])})")}
-            if any(info.get(c) for c in entry["column"].split(",")):
+            if any(info.get(c) for c in entry["column"].split("XX,XX")):
                 raise ValueError("cannot null a NOT NULL referencing column")
     changed = set()
     conn.execute("BEGIN")
```

## mutant 86
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,7 +69,7 @@
         for entry in report:
             info = {row[1]: row[3] for row in conn.execute(f"PRAGMA table_info({_q(entry['table'])})")}
             if any(info.get(c) for c in entry["column"].split(",")):
-                raise ValueError("cannot null a NOT NULL referencing column")
+                raise ValueError("XXcannot null a NOT NULL referencing columnXX")
     changed = set()
     conn.execute("BEGIN")
     try:
```
