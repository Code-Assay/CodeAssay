# task414 / tests: 6 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     if not isinstance(values, list) or any(
         isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
     ):
-        raise TypeError("values must be a list of numbers")
+        raise TypeError("XXvalues must be a list of numbersXX")
 
 
 def _number(v) -> bool:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 def cusum(values: list, threshold: float, drift: float = 0.0, target=None) -> list:
     _check_values(values)
     if not _number(threshold) or not math.isfinite(threshold) or threshold <= 0:
-        raise ValueError("threshold must be a finite positive number")
+        raise ValueError("XXthreshold must be a finite positive numberXX")
     if not _number(drift) or not math.isfinite(drift) or drift < 0:
         raise ValueError("drift must be a finite number >= 0")
     if not values:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if not _number(threshold) or not math.isfinite(threshold) or threshold <= 0:
         raise ValueError("threshold must be a finite positive number")
     if not _number(drift) or not math.isfinite(drift) or drift < 0:
-        raise ValueError("drift must be a finite number >= 0")
+        raise ValueError("XXdrift must be a finite number >= 0XX")
     if not values:
         return []
     if target is None:
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if target is None:
         target = sum(values) / len(values)
     elif not _number(target) or not math.isfinite(target):
-        raise ValueError("target must be a finite number or None")
+        raise ValueError("XXtarget must be a finite number or NoneXX")
     s_pos = s_neg = 0.0
     detections = []
     for index, x in enumerate(values):
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     _check_values(values)
     n = len(values)
     if n < 4:
-        raise ValueError("best_split needs at least four values")
+        raise ValueError("XXbest_split needs at least four valuesXX")
     best_k = None
     best_error = None
     for k in range(2, n - 1):
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     n = len(values)
     if n < 4:
         raise ValueError("best_split needs at least four values")
-    best_k = None
+    best_k = ""
     best_error = None
     for k in range(2, n - 1):
         error = _sse(values[:k]) + _sse(values[k:])
```
