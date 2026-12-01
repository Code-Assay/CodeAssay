# task236 / tests_hidden: 12 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 class LoginGuard:
     def __init__(self, max_failures: int, window_seconds: float, lockout_seconds: float, clock=None):
-        if max_failures < 1:
+        if max_failures <= 1:
             raise ValueError("max_failures must be >= 1")
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 class LoginGuard:
     def __init__(self, max_failures: int, window_seconds: float, lockout_seconds: float, clock=None):
-        if max_failures < 1:
+        if max_failures < 2:
             raise ValueError("max_failures must be >= 1")
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class LoginGuard:
     def __init__(self, max_failures: int, window_seconds: float, lockout_seconds: float, clock=None):
         if max_failures < 1:
-            raise ValueError("max_failures must be >= 1")
+            raise ValueError("XXmax_failures must be >= 1XX")
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
         if lockout_seconds <= 0:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     def __init__(self, max_failures: int, window_seconds: float, lockout_seconds: float, clock=None):
         if max_failures < 1:
             raise ValueError("max_failures must be >= 1")
-        if window_seconds <= 0:
+        if window_seconds < 0:
             raise ValueError("window_seconds must be > 0")
         if lockout_seconds <= 0:
             raise ValueError("lockout_seconds must be > 0")
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     def __init__(self, max_failures: int, window_seconds: float, lockout_seconds: float, clock=None):
         if max_failures < 1:
             raise ValueError("max_failures must be >= 1")
-        if window_seconds <= 0:
+        if window_seconds <= 1:
             raise ValueError("window_seconds must be > 0")
         if lockout_seconds <= 0:
             raise ValueError("lockout_seconds must be > 0")
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         if max_failures < 1:
             raise ValueError("max_failures must be >= 1")
         if window_seconds <= 0:
-            raise ValueError("window_seconds must be > 0")
+            raise ValueError("XXwindow_seconds must be > 0XX")
         if lockout_seconds <= 0:
             raise ValueError("lockout_seconds must be > 0")
         self.max_failures = max_failures
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
             raise ValueError("max_failures must be >= 1")
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
-        if lockout_seconds <= 0:
+        if lockout_seconds < 0:
             raise ValueError("lockout_seconds must be > 0")
         self.max_failures = max_failures
         self.window_seconds = float(window_seconds)
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
             raise ValueError("max_failures must be >= 1")
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
-        if lockout_seconds <= 0:
+        if lockout_seconds <= 1:
             raise ValueError("lockout_seconds must be > 0")
         self.max_failures = max_failures
         self.window_seconds = float(window_seconds)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
         if lockout_seconds <= 0:
-            raise ValueError("lockout_seconds must be > 0")
+            raise ValueError("XXlockout_seconds must be > 0XX")
         self.max_failures = max_failures
         self.window_seconds = float(window_seconds)
         self.lockout_seconds = float(lockout_seconds)
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         if now is not None:
             return float(now)
         if self.clock is None:
-            raise ValueError("now is required when no clock is configured")
+            raise ValueError("XXnow is required when no clock is configuredXX")
         return float(self.clock())
 
     def is_locked(self, user: str, now=None) -> bool:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     def retry_after(self, user: str, now=None) -> float:
         now = self._now(now)
         until = self._lock_until.get(user)
-        if until is None or now >= until:
+        if until is None or now > until:
             return 0.0
         return until - now
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     def retry_after(self, user: str, now=None) -> float:
         now = self._now(now)
         until = self._lock_until.get(user)
-        if until is None or now >= until:
+        if until is None and now >= until:
             return 0.0
         return until - now
```
