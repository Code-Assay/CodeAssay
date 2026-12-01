# task362 / tests_hidden: 8 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     """Bounded replay-protection registry keyed by nonce."""
 
     def __init__(self, window_seconds: int) -> None:
-        if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
+        if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 1:
             raise ValueError("window_seconds must be an int > 0")
         self._window = window_seconds
         self._seen: dict = {}
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
     def __init__(self, window_seconds: int) -> None:
         if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
-            raise ValueError("window_seconds must be an int > 0")
+            raise ValueError("XXwindow_seconds must be an int > 0XX")
         self._window = window_seconds
         self._seen: dict = {}
         self._lock = threading.Lock()
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
     @staticmethod
     def _check_int(value, name: str) -> None:
-        if isinstance(value, bool) or not isinstance(value, int):
+        if isinstance(value, bool) and not isinstance(value, int):
             raise TypeError(f"{name} must be an int")
 
     def check_and_store(self, nonce, timestamp: int, now: int) -> bool:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     @staticmethod
     def _check_int(value, name: str) -> None:
         if isinstance(value, bool) or not isinstance(value, int):
-            raise TypeError(f"{name} must be an int")
+            raise TypeError(f"XX{name} must be an intXX")
 
     def check_and_store(self, nonce, timestamp: int, now: int) -> bool:
         self._check_int(timestamp, "timestamp")
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             raise TypeError(f"{name} must be an int")
 
     def check_and_store(self, nonce, timestamp: int, now: int) -> bool:
-        self._check_int(timestamp, "timestamp")
+        self._check_int(timestamp, "XXtimestampXX")
         self._check_int(now, "now")
         if not isinstance(nonce, str) or not nonce:
             return False
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
     def check_and_store(self, nonce, timestamp: int, now: int) -> bool:
         self._check_int(timestamp, "timestamp")
-        self._check_int(now, "now")
+        self._check_int(now, "XXnowXX")
         if not isinstance(nonce, str) or not nonce:
             return False
         if abs(now - timestamp) > self._window:
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         self._check_int(now, "now")
         if not isinstance(nonce, str) or not nonce:
             return False
-        if abs(now - timestamp) > self._window:
+        if abs(now - timestamp) >= self._window:
             return False
         with self._lock:
             if nonce in self._seen:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
             return True
 
     def purge(self, now: int) -> int:
-        self._check_int(now, "now")
+        self._check_int(now, "XXnowXX")
         cutoff = now - self._window
         with self._lock:
             stale = [n for n, ts in self._seen.items() if ts < cutoff]
```
