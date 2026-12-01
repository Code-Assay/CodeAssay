# task281 / tests_hidden: 7 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 import math
 
-_AGGS = ("sum", "count", "mean", "max", "min")
+_AGGS = ("sum", "count", "XXmeanXX", "max", "min")
 
 
 def _aggregate(agg: str, values: list[float]) -> float:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return sum(values)
     if agg == "count":
         return len(values)
-    if agg == "mean":
+    if agg == "XXmeanXX":
         return sum(values) / len(values)
     if agg == "max":
         return max(values)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if agg == "count":
         return len(values)
     if agg == "mean":
-        return sum(values) / len(values)
+        return sum(values) * len(values)
     if agg == "max":
         return max(values)
     return min(values)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
               width: float, agg: str = "sum", fill: float = 0.0) -> list[tuple[float, float]]:
     """Aggregate (timestamp, value) events into fixed-width buckets over [start, end)."""
     if agg not in _AGGS:
-        raise ValueError(f"unknown agg {agg!r}")
+        raise ValueError(f"XXunknown agg {agg!r}XX")
     if width <= 0:
         raise ValueError("width must be positive")
     if end <= start:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     """Aggregate (timestamp, value) events into fixed-width buckets over [start, end)."""
     if agg not in _AGGS:
         raise ValueError(f"unknown agg {agg!r}")
-    if width <= 0:
+    if width <= 1:
         raise ValueError("width must be positive")
     if end <= start:
         raise ValueError("end must be greater than start")
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     if agg not in _AGGS:
         raise ValueError(f"unknown agg {agg!r}")
     if width <= 0:
-        raise ValueError("width must be positive")
+        raise ValueError("XXwidth must be positiveXX")
     if end <= start:
         raise ValueError("end must be greater than start")
     count = math.ceil((end - start) / width)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if width <= 0:
         raise ValueError("width must be positive")
     if end <= start:
-        raise ValueError("end must be greater than start")
+        raise ValueError("XXend must be greater than startXX")
     count = math.ceil((end - start) / width)
     buckets: list[list[float]] = [[] for _ in range(count)]
     for timestamp, value in events:
```
