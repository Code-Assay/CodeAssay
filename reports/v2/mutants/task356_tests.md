# task356 / tests: 5 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 class ShardRouter:
     def __init__(self, connections: dict, table: str) -> None:
         if not isinstance(connections, dict) or not connections:
-            raise ValueError("connections must be a non-empty dict")
+            raise ValueError("XXconnections must be a non-empty dictXX")
         if not isinstance(table, str) or not _IDENT.match(table):
             raise ValueError(f"invalid table name: {table!r}")
         self._table = table
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if not isinstance(connections, dict) or not connections:
             raise ValueError("connections must be a non-empty dict")
         if not isinstance(table, str) or not _IDENT.match(table):
-            raise ValueError(f"invalid table name: {table!r}")
+            raise ValueError(f"XXinvalid table name: {table!r}XX")
         self._table = table
         self._t = '"' + table + '"'
         self._names = sorted(connections)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     @staticmethod
     def _check_key(key) -> None:
         if not isinstance(key, str) or not key:
-            raise ValueError("key must be a non-empty str")
+            raise ValueError("XXkey must be a non-empty strXX")
 
     def shard_for(self, key: str) -> str:
         self._check_key(key)
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     def put(self, key: str, value: str) -> None:
         self._check_key(key)
         if not isinstance(value, str):
-            raise TypeError("value must be a str")
+            raise TypeError("XXvalue must be a strXX")
         conn = self._conn(key)
         conn.execute(f"INSERT OR REPLACE INTO {self._t} (key, value) VALUES (?, ?)", (key, value))
         conn.commit()
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
     def rebalance(self, new_connections: dict) -> "ShardRouter":
         if isinstance(new_connections, dict) and any(
                 new is old for new in new_connections.values() for old in self._conns.values()):
-            raise ValueError("new_connections must not reuse a connection of this router")
+            raise ValueError("XXnew_connections must not reuse a connection of this routerXX")
         target = ShardRouter(new_connections, self._table)
         for name in self._names:
             for key, value in self._conns[name].execute(f"SELECT key, value FROM {self._t}").fetchall():
```
