# task353 / tests_hidden: 8 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         conn.execute("CREATE TABLE IF NOT EXISTS events (seq INTEGER PRIMARY KEY AUTOINCREMENT, stream TEXT NOT NULL, "
                      "type TEXT NOT NULL, payload TEXT NOT NULL, version INTEGER NOT NULL, recorded_at INTEGER NOT NULL)")
         conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS events_stream_version ON events (stream, version)")
-        if not conn.in_transaction:
+        if  conn.in_transaction:
             conn.commit()
 
     def version(self, stream: str) -> int:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
     def append(self, stream: str, type: str, payload: dict, now: int, expected_version=None) -> int:
         if not isinstance(stream, str) or not stream or not isinstance(type, str) or not type:
-            raise ValueError("stream and type must be non-empty str")
+            raise ValueError("XXstream and type must be non-empty strXX")
         if not isinstance(payload, dict):
             raise TypeError("payload must be a dict")
         try:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         if not isinstance(stream, str) or not stream or not isinstance(type, str) or not type:
             raise ValueError("stream and type must be non-empty str")
         if not isinstance(payload, dict):
-            raise TypeError("payload must be a dict")
+            raise TypeError("XXpayload must be a dictXX")
         try:
             encoded = json.dumps(payload, sort_keys=True)
         except (TypeError, ValueError) as exc:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         try:
             encoded = json.dumps(payload, sort_keys=True)
         except (TypeError, ValueError) as exc:
-            raise TypeError("payload must be JSON-serializable") from exc
+            raise TypeError("XXpayload must be JSON-serializableXX") from exc
         started = not self._conn.in_transaction
         self._conn.execute("SAVEPOINT es_append")
         try:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
             encoded = json.dumps(payload, sort_keys=True)
         except (TypeError, ValueError) as exc:
             raise TypeError("payload must be JSON-serializable") from exc
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         self._conn.execute("SAVEPOINT es_append")
         try:
             current = self.version(stream)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
             encoded = json.dumps(payload, sort_keys=True)
         except (TypeError, ValueError) as exc:
             raise TypeError("payload must be JSON-serializable") from exc
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT es_append")
         try:
             current = self.version(stream)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         try:
             current = self.version(stream)
             if expected_version is not None and expected_version != current:
-                raise VersionConflict(f"expected version {expected_version}, stream is at {current}")
+                raise VersionConflict(f"XXexpected version {expected_version}, stream is at {current}XX")
             self._conn.execute("INSERT INTO events (stream, type, payload, version, recorded_at) VALUES (?, ?, ?, ?, ?)",
                                (stream, type, encoded, current + 1, now))
         except Exception:
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
             if expected_version is not None and expected_version != current:
                 raise VersionConflict(f"expected version {expected_version}, stream is at {current}")
             self._conn.execute("INSERT INTO events (stream, type, payload, version, recorded_at) VALUES (?, ?, ?, ?, ?)",
-                               (stream, type, encoded, current + 1, now))
+                               (stream, type, encoded, current + 2, now))
         except Exception:
             self._conn.execute("ROLLBACK TO SAVEPOINT es_append")
             self._conn.execute("RELEASE SAVEPOINT es_append")
```
