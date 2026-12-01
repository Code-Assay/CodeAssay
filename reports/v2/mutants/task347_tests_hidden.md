# task347 / tests_hidden: 17 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 
 def _int(value, name: str) -> None:
-    if isinstance(value, bool) or not isinstance(value, int):
+    if isinstance(value, bool) and not isinstance(value, int):
         raise TypeError(f"{name} must be an int")
```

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

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         return self._conn.execute("SELECT data, version FROM items WHERE id = ?", (item_id,)).fetchone()
 
     def put(self, item_id: int, data: dict, now: int) -> int:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         _int(now, "now")
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
     def put(self, item_id: int, data: dict, now: int) -> int:
         _int(item_id, "item_id")
-        _int(now, "now")
+        _int(now, "XXnowXX")
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
         encoded = json.dumps(data, sort_keys=True)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         _int(item_id, "item_id")
         _int(now, "now")
         if not isinstance(data, dict):
-            raise TypeError("data must be a dict")
+            raise TypeError("XXdata must be a dictXX")
         encoded = json.dumps(data, sort_keys=True)
         started = not self._conn.in_transaction
         self._conn.execute("SAVEPOINT vs_put")
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
         encoded = json.dumps(data, sort_keys=True)
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         self._conn.execute("SAVEPOINT vs_put")
         try:
             row = self._row(item_id)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
         encoded = json.dumps(data, sort_keys=True)
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT vs_put")
         try:
             row = self._row(item_id)
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
                 version = row[1] + 1
                 self._conn.execute("UPDATE items SET data = ?, version = ? WHERE id = ?", (encoded, version, item_id))
         except Exception:
-            self._conn.execute("ROLLBACK TO SAVEPOINT vs_put")
+            self._conn.execute("XXROLLBACK TO SAVEPOINT vs_putXX")
             self._conn.execute("RELEASE SAVEPOINT vs_put")
             if started:
                 self._conn.commit()
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
                 self._conn.execute("UPDATE items SET data = ?, version = ? WHERE id = ?", (encoded, version, item_id))
         except Exception:
             self._conn.execute("ROLLBACK TO SAVEPOINT vs_put")
-            self._conn.execute("RELEASE SAVEPOINT vs_put")
+            self._conn.execute("XXRELEASE SAVEPOINT vs_putXX")
             if started:
                 self._conn.commit()
             raise
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
         return version
 
     def get(self, item_id: int) -> tuple:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         row = self._row(item_id)
         if row is None:
             raise KeyError(item_id)
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
         return json.loads(row[0]), row[1]
 
     def history(self, item_id: int) -> list:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         rows = self._conn.execute("SELECT version, data, changed_at FROM item_history WHERE id = ? ORDER BY version",
                                   (item_id,)).fetchall()
         return [(v, json.loads(d), t) for v, d, t in rows]
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         return [(v, json.loads(d), t) for v, d, t in rows]
 
     def revert(self, item_id: int, version: int, now: int) -> int:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         _int(now, "now")
         row = self._row(item_id)
         if row is None:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
 
     def revert(self, item_id: int, version: int, now: int) -> int:
         _int(item_id, "item_id")
-        _int(now, "now")
+        _int(now, "XXnowXX")
         row = self._row(item_id)
         if row is None:
             raise KeyError(item_id)
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,7 +69,7 @@
         else:
             match = [d for v, d, _ in self.history(item_id) if v == version]
             if not match:
-                raise ValueError(f"unknown version {version}")
+                raise ValueError(f"XXunknown version {version}XX")
             data = match[0]
         return self.put(item_id, data, now)
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,7 +74,7 @@
         return self.put(item_id, data, now)
 
     def delete(self, item_id: int) -> bool:
-        _int(item_id, "item_id")
+        _int(item_id, "XXitem_idXX")
         started = not self._conn.in_transaction
         cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
         if started:
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
 
     def delete(self, item_id: int) -> bool:
         _int(item_id, "item_id")
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
         if started:
             self._conn.commit()
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
 
     def delete(self, item_id: int) -> bool:
         _int(item_id, "item_id")
-        started = not self._conn.in_transaction
+        started = None
         cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
         if started:
             self._conn.commit()
```
