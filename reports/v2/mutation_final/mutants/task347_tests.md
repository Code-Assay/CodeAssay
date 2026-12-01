# task347 / tests: 12 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _int(value, name: str) -> None:
     if isinstance(value, bool) or not isinstance(value, int):
-        raise TypeError(f"{name} must be an int")
+        raise TypeError(f"XX{name} must be an intXX")
 
 
 class VersionedStore:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         conn.execute("CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, data TEXT NOT NULL, version INTEGER NOT NULL)")
         conn.execute("CREATE TABLE IF NOT EXISTS item_history (id INTEGER NOT NULL, version INTEGER NOT NULL, "
                      "data TEXT NOT NULL, changed_at INTEGER NOT NULL, PRIMARY KEY(id, version))")
-        if not conn.in_transaction:
+        if  conn.in_transaction:
             conn.commit()
 
     def _row(self, item_id: int):
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         return self._conn.execute("SELECT data, version FROM items WHERE id = ?", (item_id,)).fetchone()
 
     def put(self, item_id: int, data: dict, now: int) -> int:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         _int(now, "now")
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 
     def put(self, item_id: int, data: dict, now: int) -> int:
         _int(item_id, "item_id")
-        _int(now, "now")
+        _int(now, "XXnowXX")
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
         encoded = json.dumps(data, sort_keys=True)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         _int(item_id, "item_id")
         _int(now, "now")
         if not isinstance(data, dict):
-            raise TypeError("data must be a dict")
+            raise TypeError("XXdata must be a dictXX")
         encoded = json.dumps(data, sort_keys=True)
         started = not self._conn.in_transaction
         self._conn.execute("SAVEPOINT vs_put")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
         encoded = json.dumps(data, sort_keys=True)
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT vs_put")
         try:
             row = self._row(item_id)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
         return version
 
     def get(self, item_id: int) -> tuple:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         row = self._row(item_id)
         if row is None:
             raise KeyError(item_id)
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         return json.loads(row[0]), row[1]
 
     def history(self, item_id: int) -> list:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         rows = self._conn.execute("SELECT version, data, changed_at FROM item_history WHERE id = ? ORDER BY version",
                                   (item_id,)).fetchall()
         return [(v, json.loads(d), t) for v, d, t in rows]
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         return [(v, json.loads(d), t) for v, d, t in rows]
 
     def revert(self, item_id: int, version: int, now: int) -> int:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         _int(now, "now")
         row = self._row(item_id)
         if row is None:
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
 
     def revert(self, item_id: int, version: int, now: int) -> int:
         _int(item_id, "item_id")
-        _int(now, "now")
+        _int(now, "XXnowXX")
         row = self._row(item_id)
         if row is None:
             raise KeyError(item_id)
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         else:
             match = [d for v, d, _ in self.history(item_id) if v == version]
             if not match:
-                raise ValueError(f"unknown version {version}")
+                raise ValueError(f"XXunknown version {version}XX")
             data = match[0]
         return self.put(item_id, data, now)
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
         return self.put(item_id, data, now)
 
     def delete(self, item_id: int) -> bool:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         started = not self._conn.in_transaction
         cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
         if started:
```
