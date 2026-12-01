# task348 / tests: 4 surviving mutants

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
