# task258 / tests_hidden: 13 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 class CircuitBreaker:
     def __init__(self, failure_threshold, recovery_seconds, clock):
-        if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int):
+        if isinstance(failure_threshold, bool) and not isinstance(failure_threshold, int):
             raise TypeError("failure_threshold must be an int")
         if failure_threshold < 1:
             raise ValueError("failure_threshold must be >= 1")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 class CircuitBreaker:
     def __init__(self, failure_threshold, recovery_seconds, clock):
         if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int):
-            raise TypeError("failure_threshold must be an int")
+            raise TypeError("XXfailure_threshold must be an intXX")
         if failure_threshold < 1:
             raise ValueError("failure_threshold must be >= 1")
         if recovery_seconds < 0:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         if isinstance(failure_threshold, bool) or not isinstance(failure_threshold, int):
             raise TypeError("failure_threshold must be an int")
         if failure_threshold < 1:
-            raise ValueError("failure_threshold must be >= 1")
+            raise ValueError("XXfailure_threshold must be >= 1XX")
         if recovery_seconds < 0:
             raise ValueError("recovery_seconds must be >= 0")
         self.failure_threshold = failure_threshold
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             raise TypeError("failure_threshold must be an int")
         if failure_threshold < 1:
             raise ValueError("failure_threshold must be >= 1")
-        if recovery_seconds < 0:
+        if recovery_seconds <= 0:
             raise ValueError("recovery_seconds must be >= 0")
         self.failure_threshold = failure_threshold
         self.recovery_seconds = float(recovery_seconds)
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             raise TypeError("failure_threshold must be an int")
         if failure_threshold < 1:
             raise ValueError("failure_threshold must be >= 1")
-        if recovery_seconds < 0:
+        if recovery_seconds < 1:
             raise ValueError("recovery_seconds must be >= 0")
         self.failure_threshold = failure_threshold
         self.recovery_seconds = float(recovery_seconds)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         if failure_threshold < 1:
             raise ValueError("failure_threshold must be >= 1")
         if recovery_seconds < 0:
-            raise ValueError("recovery_seconds must be >= 0")
+            raise ValueError("XXrecovery_seconds must be >= 0XX")
         self.failure_threshold = failure_threshold
         self.recovery_seconds = float(recovery_seconds)
         self.clock = clock
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         self._lock = threading.Lock()
         self._failures = 0
         self._opened_at = None
-        self._trial_running = False
+        self._trial_running = None
 
     def _state_locked(self):
         if self._opened_at is None:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
     def reset(self):
         with self._lock:
-            self._failures = 0
+            self._failures = 1
             self._opened_at = None
             self._trial_running = False
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         with self._lock:
             self._failures = 0
             self._opened_at = None
-            self._trial_running = False
+            self._trial_running = None
 
     def call(self, fn, *args, **kwargs):
         with self._lock:
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
             trial_busy = self._trial_running
             state = self._state_locked()
             if state == "open" or (state == "half_open" and trial_busy):
-                raise CircuitOpenError("circuit is open")
+                raise CircuitOpenError("XXcircuit is openXX")
             if state == "half_open":
                 self._trial_running = True
         try:
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         except BaseException:
             with self._lock:
                 if state == "half_open":
-                    self._trial_running = False
+                    self._trial_running = None
                     self._opened_at = self.clock()
                 else:
                     self._failures += 1
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         with self._lock:
             self._failures = 0
             if state == "half_open":
-                self._trial_running = False
+                self._trial_running = True
                 self._opened_at = None
         return result
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         with self._lock:
             self._failures = 0
             if state == "half_open":
-                self._trial_running = False
+                self._trial_running = None
                 self._opened_at = None
         return result
```
