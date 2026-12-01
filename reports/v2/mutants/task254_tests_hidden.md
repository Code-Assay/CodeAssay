# task254 / tests_hidden: 4 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 class SlidingWindowLimiter:
     def __init__(self, limit, window_seconds, clock):
         if limit < 1:
-            raise ValueError("limit must be >= 1")
+            raise ValueError("XXlimit must be >= 1XX")
         if window_seconds <= 0:
             raise ValueError("window_seconds must be > 0")
         self.limit = limit
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     def __init__(self, limit, window_seconds, clock):
         if limit < 1:
             raise ValueError("limit must be >= 1")
-        if window_seconds <= 0:
+        if window_seconds < 0:
             raise ValueError("window_seconds must be > 0")
         self.limit = limit
         self.window_seconds = float(window_seconds)
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     def __init__(self, limit, window_seconds, clock):
         if limit < 1:
             raise ValueError("limit must be >= 1")
-        if window_seconds <= 0:
+        if window_seconds <= 1:
             raise ValueError("window_seconds must be > 0")
         self.limit = limit
         self.window_seconds = float(window_seconds)
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if limit < 1:
             raise ValueError("limit must be >= 1")
         if window_seconds <= 0:
-            raise ValueError("window_seconds must be > 0")
+            raise ValueError("XXwindow_seconds must be > 0XX")
         self.limit = limit
         self.window_seconds = float(window_seconds)
         self.clock = clock
```
