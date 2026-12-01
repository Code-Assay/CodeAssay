# task355 / tests_hidden: 11 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class Outbox:
     def __init__(self, conn, max_attempts: int = 5) -> None:
         if isinstance(max_attempts, bool) or not isinstance(max_attempts, int) or max_attempts < 1:
-            raise ValueError("max_attempts must be an int >= 1")
+            raise ValueError("XXmax_attempts must be an int >= 1XX")
         self._conn = conn
         self._max = max_attempts
         conn.execute("CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, topic TEXT NOT NULL, "
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
     def enqueue(self, topic: str, payload: dict, now: int) -> int:
         if not isinstance(topic, str) or not topic:
-            raise ValueError("topic must be a non-empty str")
+            raise ValueError("XXtopic must be a non-empty strXX")
         if not isinstance(payload, dict):
             raise TypeError("payload must be a dict")
         cur = self._conn.execute("INSERT INTO outbox (topic, payload, created_at) VALUES (?, ?, ?)",
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if not isinstance(topic, str) or not topic:
             raise ValueError("topic must be a non-empty str")
         if not isinstance(payload, dict):
-            raise TypeError("payload must be a dict")
+            raise TypeError("XXpayload must be a dictXX")
         cur = self._conn.execute("INSERT INTO outbox (topic, payload, created_at) VALUES (?, ?, ?)",
                                  (topic, json.dumps(payload, sort_keys=True), now))
         return cur.lastrowid
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
                                  (topic, json.dumps(payload, sort_keys=True), now))
         return cur.lastrowid
 
-    def drain(self, sender, now: int, batch: int = 10) -> tuple:
+    def drain(self, sender, now: int, batch: int = 11) -> tuple:
         if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
             raise ValueError("batch must be an int >= 1")
         rows = self._conn.execute("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL AND attempts < ? "
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         return cur.lastrowid
 
     def drain(self, sender, now: int, batch: int = 10) -> tuple:
-        if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
+        if isinstance(batch, bool) or not isinstance(batch, int) or batch <= 1:
             raise ValueError("batch must be an int >= 1")
         rows = self._conn.execute("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL AND attempts < ? "
                                   "ORDER BY id LIMIT ?", (self._max, batch)).fetchall()
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         return cur.lastrowid
 
     def drain(self, sender, now: int, batch: int = 10) -> tuple:
-        if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
+        if isinstance(batch, bool) or not isinstance(batch, int) or batch < 2:
             raise ValueError("batch must be an int >= 1")
         rows = self._conn.execute("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL AND attempts < ? "
                                   "ORDER BY id LIMIT ?", (self._max, batch)).fetchall()
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         return cur.lastrowid
 
     def drain(self, sender, now: int, batch: int = 10) -> tuple:
-        if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
+        if isinstance(batch, bool) and not isinstance(batch, int) or batch < 1:
             raise ValueError("batch must be an int >= 1")
         rows = self._conn.execute("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL AND attempts < ? "
                                   "ORDER BY id LIMIT ?", (self._max, batch)).fetchall()
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
     def drain(self, sender, now: int, batch: int = 10) -> tuple:
         if isinstance(batch, bool) or not isinstance(batch, int) or batch < 1:
-            raise ValueError("batch must be an int >= 1")
+            raise ValueError("XXbatch must be an int >= 1XX")
         rows = self._conn.execute("SELECT id, topic, payload FROM outbox WHERE sent_at IS NULL AND attempts < ? "
                                   "ORDER BY id LIMIT ?", (self._max, batch)).fetchall()
         sent = failed = 0
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                 sender(topic, json.loads(payload))
             except Exception:
                 self._conn.execute("UPDATE outbox SET attempts = attempts + 1 WHERE id = ?", (row_id,))
-                failed += 1
+                failed = 1
             else:
                 self._conn.execute("UPDATE outbox SET sent_at = ? WHERE id = ?", (now, row_id))
                 sent += 1
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,5 +48,5 @@
                                   (self._max,)).fetchall()
 
     def sent(self) -> list:
-        return [r[0] for r in self._conn.execute("SELECT id FROM outbox WHERE sent_at IS NOT NULL ORDER BY id")]
+        return [r[1] for r in self._conn.execute("SELECT id FROM outbox WHERE sent_at IS NOT NULL ORDER BY id")]
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,5 +48,5 @@
                                   (self._max,)).fetchall()
 
     def sent(self) -> list:
-        return [r[0] for r in self._conn.execute("SELECT id FROM outbox WHERE sent_at IS NOT NULL ORDER BY id")]
+        return [r[0] for r in self._conn.execute("XXSELECT id FROM outbox WHERE sent_at IS NOT NULL ORDER BY idXX")]
```
