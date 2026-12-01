# task414 / tests_hidden: 16 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _check_values(values) -> None:
     if not isinstance(values, list) or any(
-        isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
+        isinstance(v, bool) and not isinstance(v, (int, float)) for v in values
     ):
         raise TypeError("values must be a list of numbers")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 
 def _check_values(values) -> None:
-    if not isinstance(values, list) or any(
+    if not isinstance(values, list) and any(
         isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
     ):
         raise TypeError("values must be a list of numbers")
```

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

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 
 def _number(v) -> bool:
-    return isinstance(v, (int, float)) and not isinstance(v, bool)
+    return isinstance(v, (int, float)) or not isinstance(v, bool)
 
 
 def cusum(values: list, threshold: float, drift: float = 0.0, target=None) -> list:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 def cusum(values: list, threshold: float, drift: float = 0.0, target=None) -> list:
     _check_values(values)
-    if not _number(threshold) or not math.isfinite(threshold) or threshold <= 0:
+    if not _number(threshold) or not math.isfinite(threshold) or threshold < 0:
         raise ValueError("threshold must be a finite positive number")
     if not _number(drift) or not math.isfinite(drift) or drift < 0:
         raise ValueError("drift must be a finite number >= 0")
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

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     if not values:
         return []
     if target is None:
-        target = sum(values) / len(values)
+        target = sum(values) * len(values)
     elif not _number(target) or not math.isfinite(target):
         raise ValueError("target must be a finite number or None")
     s_pos = s_neg = 0.0
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     if not values:
         return []
     if target is None:
-        target = sum(values) / len(values)
+        target = None
     elif not _number(target) or not math.isfinite(target):
         raise ValueError("target must be a finite number or None")
     s_pos = s_neg = 0.0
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

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     s_pos = s_neg = 0.0
     detections = []
     for index, x in enumerate(values):
-        deviation = x - target
+        deviation = x + target
         s_pos = max(0.0, s_pos + deviation - drift)
         s_neg = max(0.0, s_neg - deviation - drift)
         if s_pos > threshold or s_neg > threshold:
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

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
     best_error = None
     for k in range(2, n - 1):
         error = _sse(values[:k]) + _sse(values[k:])
-        if best_error is None or error < best_error:
+        if best_error is None or error <= best_error:
             best_error = error
             best_k = k
     return best_k, best_error
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,5 +64,5 @@
     if total == 0:
         return None
     k, error = best_split(values)
-    return k if error <= total / 2 else None
+    return k if error < total / 2 else None
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,5 +64,5 @@
     if total == 0:
         return None
     k, error = best_split(values)
-    return k if error <= total / 2 else None
+    return k if error <= total / 3 else None
```
