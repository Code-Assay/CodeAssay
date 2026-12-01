# task231 / tests_hidden: 13 surviving mutants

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

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
     for child in names:
         for fk in conn.execute(f"PRAGMA foreign_key_list({_ident(child)})"):
-            if fk[2].lower() == table.lower() and fk[4] in (None, "id"):
+            if fk[2].lower() == table.lower() or fk[4] in (None, "id"):
                 links.append((_ident(child), _ident(fk[3])))
     return links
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

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     if not key_columns:
         raise ValueError("key_columns must not be empty")
     key_sql = ", ".join(_ident(c) for c in key_columns)
-    if keep not in ("max_id", "min_id"):
+    if keep not in ("max_id", "XXmin_idXX"):
         raise ValueError(f"unknown keep mode: {keep!r}")
 
     started = not conn.in_transaction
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

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         for ids in groups.values():
             if len(ids) < 2:
                 continue
-            result["groups"] += 1
+            result["groups"] = 1
             kept = max(ids) if keep == "max_id" else min(ids)
             for old in ids:
                 if old == kept:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
             kept = max(ids) if keep == "max_id" else min(ids)
             for old in ids:
                 if old == kept:
-                    continue
+                    break
                 for child_sql, col_sql in links:
                     cur = conn.execute(
                         f"UPDATE {child_sql} SET {col_sql} = ? WHERE {col_sql} = ?", (kept, old)
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
                     cur = conn.execute(
                         f"UPDATE {child_sql} SET {col_sql} = ? WHERE {col_sql} = ?", (kept, old)
                     )
-                    result["remapped"] += cur.rowcount
+                    result["remapped"] = cur.rowcount
                 cur = conn.execute(f"DELETE FROM {table_sql} WHERE id = ?", (old,))
                 result["deleted"] += cur.rowcount
         if started:
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
                     )
                     result["remapped"] += cur.rowcount
                 cur = conn.execute(f"DELETE FROM {table_sql} WHERE id = ?", (old,))
-                result["deleted"] += cur.rowcount
+                result["deleted"] = cur.rowcount
         if started:
             conn.commit()
         else:
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         if started:
             conn.rollback()
         else:
-            conn.execute("ROLLBACK TO SAVEPOINT merge_duplicates")
+            conn.execute("XXROLLBACK TO SAVEPOINT merge_duplicatesXX")
             conn.execute("RELEASE SAVEPOINT merge_duplicates")
         raise
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,6 +64,6 @@
             conn.rollback()
         else:
             conn.execute("ROLLBACK TO SAVEPOINT merge_duplicates")
-            conn.execute("RELEASE SAVEPOINT merge_duplicates")
+            conn.execute("XXRELEASE SAVEPOINT merge_duplicatesXX")
         raise
```
