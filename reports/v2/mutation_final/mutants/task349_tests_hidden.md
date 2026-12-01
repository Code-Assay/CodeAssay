# task349 / tests_hidden: 15 surviving mutants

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

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
                 _q(c)
         elif names != set(columns):
             raise ValueError("all rows must have the same keys")
-    if not set(key_columns) <= set(columns):
+    if not set(key_columns) < set(columns):
         raise ValueError("every key column must be present in the rows")
     non_keys = [c for c in columns if c not in key_columns]
     where = " AND ".join(f"{_q(k)} IS ?" for k in key_columns)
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

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     if not set(key_columns) <= set(columns):
         raise ValueError("every key column must be present in the rows")
     non_keys = [c for c in columns if c not in key_columns]
-    where = " AND ".join(f"{_q(k)} IS ?" for k in key_columns)
+    where = "XX AND XX".join(f"{_q(k)} IS ?" for k in key_columns)
     select = (", ".join(_q(c) for c in non_keys) or "1")
     insert = f"INSERT INTO {t} ({', '.join(_q(c) for c in columns)}) VALUES ({', '.join('?' for _ in columns)})"
     update = f"UPDATE {t} SET {', '.join(f'{_q(c)} = ?' for c in non_keys)} WHERE {where}" if non_keys else None
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("every key column must be present in the rows")
     non_keys = [c for c in columns if c not in key_columns]
     where = " AND ".join(f"{_q(k)} IS ?" for k in key_columns)
-    select = (", ".join(_q(c) for c in non_keys) or "1")
+    select = (", ".join(_q(c) for c in non_keys) or "XX1XX")
     insert = f"INSERT INTO {t} ({', '.join(_q(c) for c in columns)}) VALUES ({', '.join('?' for _ in columns)})"
     update = f"UPDATE {t} SET {', '.join(f'{_q(c)} = ?' for c in non_keys)} WHERE {where}" if non_keys else None
     conn.execute("BEGIN")
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 existing = conn.execute(f"SELECT {select} FROM {t} WHERE {where}", key_values).fetchone()
                 if existing is None:
                     conn.execute(insert, tuple(row[c] for c in columns))
-                    result["inserted"] += 1
+                    result["inserted"] = 1
                 elif not non_keys or tuple(existing) == tuple(row[c] for c in non_keys):
                     result["unchanged"] += 1
                 else:
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
                     conn.execute(insert, tuple(row[c] for c in columns))
                     result["inserted"] += 1
                 elif not non_keys or tuple(existing) == tuple(row[c] for c in non_keys):
-                    result["unchanged"] += 1
+                    result["unchanged"] = 1
                 else:
                     conn.execute(update, tuple(row[c] for c in non_keys) + key_values)
                     result["updated"] += 1
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
                     result["unchanged"] += 1
                 else:
                     conn.execute(update, tuple(row[c] for c in non_keys) + key_values)
-                    result["updated"] += 1
+                    result["updated"] = 1
                 conn.execute("RELEASE SAVEPOINT row_sp")
             except sqlite3.Error as exc:
                 conn.execute("ROLLBACK TO SAVEPOINT row_sp")
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
                     result["updated"] += 1
                 conn.execute("RELEASE SAVEPOINT row_sp")
             except sqlite3.Error as exc:
-                conn.execute("ROLLBACK TO SAVEPOINT row_sp")
+                conn.execute("XXROLLBACK TO SAVEPOINT row_spXX")
                 conn.execute("RELEASE SAVEPOINT row_sp")
                 result["errors"].append((index, str(exc)))
         conn.commit()
```

## mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
                 conn.execute("RELEASE SAVEPOINT row_sp")
             except sqlite3.Error as exc:
                 conn.execute("ROLLBACK TO SAVEPOINT row_sp")
-                conn.execute("RELEASE SAVEPOINT row_sp")
+                conn.execute("XXRELEASE SAVEPOINT row_spXX")
                 result["errors"].append((index, str(exc)))
         conn.commit()
     except Exception:
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
             except sqlite3.Error as exc:
                 conn.execute("ROLLBACK TO SAVEPOINT row_sp")
                 conn.execute("RELEASE SAVEPOINT row_sp")
-                result["errors"].append((index, str(exc)))
+                result["XXerrorsXX"].append((index, str(exc)))
         conn.commit()
     except Exception:
         conn.rollback()
```
