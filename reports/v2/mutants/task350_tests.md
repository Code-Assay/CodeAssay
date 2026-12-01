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

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         ref_table = parts[0][1]
         cols = [p[2] for p in parts]
         pks = _pk_columns(conn, ref_table)
-        if any(p[3] is None for p in parts) and len(pks) < len(parts):
+        if any(p[3] is not None for p in parts) and len(pks) < len(parts):
             raise ValueError(f"primary key of {ref_table!r} has fewer columns than the foreign key")
         ref_cols = [p[3] if p[3] is not None else pks[i] for i, p in enumerate(parts)]
         for name in [ref_table] + cols + ref_cols:
```

## mutant 42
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

## mutant 72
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

## mutant 82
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

## mutant 83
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
