# task348 / tests_hidden: 9 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class KeyValueTable:
     def __init__(self, conn, table: str) -> None:
         if not isinstance(table, str) or not _IDENT.match(table):
-            raise ValueError(f"invalid table name: {table!r}")
+            raise ValueError(f"XXinvalid table name: {table!r}XX")
         self._conn = conn
         self._t = '"' + table + '"'
         conn.execute(f"CREATE TABLE IF NOT EXISTS {self._t} (namespace TEXT NOT NULL, key TEXT NOT NULL, "
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     @staticmethod
     def _check_names(ns, key) -> None:
         if not isinstance(ns, str) or not ns or not isinstance(key, str) or not key:
-            raise ValueError("namespace and key must be non-empty str")
+            raise ValueError("XXnamespace and key must be non-empty strXX")
 
     def set(self, ns: str, key: str, value: str, now: int, ttl=None) -> None:
         self._check_names(ns, key)
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     def set(self, ns: str, key: str, value: str, now: int, ttl=None) -> None:
         self._check_names(ns, key)
         if not isinstance(value, str):
-            raise TypeError("value must be a str")
+            raise TypeError("XXvalue must be a strXX")
         if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
             raise ValueError("ttl must be an int > 0")
         expires = None if ttl is None else now + ttl
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self._check_names(ns, key)
         if not isinstance(value, str):
             raise TypeError("value must be a str")
-        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
+        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl < 0):
             raise ValueError("ttl must be an int > 0")
         expires = None if ttl is None else now + ttl
         self._conn.execute(f"INSERT OR REPLACE INTO {self._t} (namespace, key, value, expires_at) VALUES (?, ?, ?, ?)",
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self._check_names(ns, key)
         if not isinstance(value, str):
             raise TypeError("value must be a str")
-        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
+        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 1):
             raise ValueError("ttl must be an int > 0")
         expires = None if ttl is None else now + ttl
         self._conn.execute(f"INSERT OR REPLACE INTO {self._t} (namespace, key, value, expires_at) VALUES (?, ?, ?, ?)",
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self._check_names(ns, key)
         if not isinstance(value, str):
             raise TypeError("value must be a str")
-        if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
+        if ttl is not None and (isinstance(ttl, bool) and not isinstance(ttl, int) or ttl <= 0):
             raise ValueError("ttl must be an int > 0")
         expires = None if ttl is None else now + ttl
         self._conn.execute(f"INSERT OR REPLACE INTO {self._t} (namespace, key, value, expires_at) VALUES (?, ?, ?, ?)",
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         if not isinstance(value, str):
             raise TypeError("value must be a str")
         if ttl is not None and (isinstance(ttl, bool) or not isinstance(ttl, int) or ttl <= 0):
-            raise ValueError("ttl must be an int > 0")
+            raise ValueError("XXttl must be an int > 0XX")
         expires = None if ttl is None else now + ttl
         self._conn.execute(f"INSERT OR REPLACE INTO {self._t} (namespace, key, value, expires_at) VALUES (?, ?, ?, ?)",
                            (ns, key, value, expires))
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         return [r[0] for r in rows]
 
     def purge(self, now: int) -> int:
-        cur = self._conn.execute(f"DELETE FROM {self._t} WHERE expires_at IS NOT NULL AND expires_at <= ?", (now,))
+        cur = self._conn.execute(f"XXDELETE FROM {self._t} WHERE expires_at IS NOT NULL AND expires_at <= ?XX", (now,))
         self._conn.commit()
         return cur.rowcount
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         return [r[0] for r in rows]
 
     def purge(self, now: int) -> int:
-        cur = self._conn.execute(f"DELETE FROM {self._t} WHERE expires_at IS NOT NULL AND expires_at <= ?", (now,))
+        cur = None
         self._conn.commit()
         return cur.rowcount
```
