# task385 / tests_hidden: 5 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _positive_int(value, name: str) -> int:
     if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
-        raise ValueError(f"{name} must be a positive int")
+        raise ValueError(f"XX{name} must be a positive intXX")
     return value
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 class RateLimitWindow:
     def __init__(self, limit: int, window_seconds: int) -> None:
-        self.limit = _positive_int(limit, "limit")
+        self.limit = _positive_int(limit, "XXlimitXX")
         self.window_seconds = _positive_int(window_seconds, "window_seconds")
         self._counts: dict[tuple[str, int], int] = {}
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 class RateLimitWindow:
     def __init__(self, limit: int, window_seconds: int) -> None:
         self.limit = _positive_int(limit, "limit")
-        self.window_seconds = _positive_int(window_seconds, "window_seconds")
+        self.window_seconds = _positive_int(window_seconds, "XXwindow_secondsXX")
         self._counts: dict[tuple[str, int], int] = {}
 
     def hit(self, key: str, now: int) -> dict:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         self._counts: dict[tuple[str, int], int] = {}
 
     def hit(self, key: str, now: int) -> dict:
-        if isinstance(now, bool) or not isinstance(now, int):
+        if isinstance(now, bool) and not isinstance(now, int):
             raise ValueError("now must be an int")
         start = now - (now % self.window_seconds)
         self._counts = {k: v for k, v in self._counts.items() if k[1] >= start}
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
     def hit(self, key: str, now: int) -> dict:
         if isinstance(now, bool) or not isinstance(now, int):
-            raise ValueError("now must be an int")
+            raise ValueError("XXnow must be an intXX")
         start = now - (now % self.window_seconds)
         self._counts = {k: v for k, v in self._counts.items() if k[1] >= start}
         count = self._counts.get((key, start), 0) + 1
```
