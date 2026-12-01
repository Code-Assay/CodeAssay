# task281 / tests: 3 surviving mutants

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
