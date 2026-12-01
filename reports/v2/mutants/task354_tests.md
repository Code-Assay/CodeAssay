# task354 / tests: 3 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _check(name) -> str:
     if not isinstance(name, str) or not _IDENT.match(name):
-        raise ValueError(f"invalid SQL identifier: {name!r}")
+        raise ValueError(f"XXinvalid SQL identifier: {name!r}XX")
     return name
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[1], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[2]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```
