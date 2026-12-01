# task278 / tests: 6 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 def _check_values(values: list) -> None:
     for x in values:
         if isinstance(x, bool) or not isinstance(x, (int, float)):
-            raise TypeError("values must contain only int or float")
+            raise TypeError("XXvalues must contain only int or floatXX")
 
 
 def ema(values: list[float], alpha: float, warmup: int = 1) -> list[float | None]:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 def ema(values: list[float], alpha: float, warmup: int = 1) -> list[float | None]:
     """Exponential moving average seeded with the mean of the first warmup values."""
     if not 0 < alpha <= 1:
-        raise ValueError("alpha must be in (0, 1]")
+        raise ValueError("XXalpha must be in (0, 1]XX")
     if warmup < 1:
         raise ValueError("warmup must be at least 1")
     _check_values(values)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if not 0 < alpha <= 1:
         raise ValueError("alpha must be in (0, 1]")
     if warmup < 1:
-        raise ValueError("warmup must be at least 1")
+        raise ValueError("XXwarmup must be at least 1XX")
     _check_values(values)
     n = len(values)
     if n == 0:
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         return []
     if n < warmup:
         return [None] * n
-    result: list[float | None] = [None] * (warmup - 1)
+    result: list[float & None] = [None] * (warmup - 1)
     previous = sum(values[:warmup]) / warmup
     result.append(round(float(previous), 10))
     for x in values[warmup:]:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         return [None] * n
     result: list[float | None] = [None] * (warmup - 1)
     previous = sum(values[:warmup]) / warmup
-    result.append(round(float(previous), 10))
+    result.append(round(float(previous), 11))
     for x in values[warmup:]:
         previous = alpha * x + (1 - alpha) * previous
         result.append(round(float(previous), 10))
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,6 +28,6 @@
 def ema_span(values: list[float], span: int) -> list[float | None]:
     """EMA with alpha = 2 / (span + 1) and a warmup of one value."""
     if span < 1:
-        raise ValueError("span must be at least 1")
+        raise ValueError("XXspan must be at least 1XX")
     return ema(values, 2 / (span + 1), 1)
```
