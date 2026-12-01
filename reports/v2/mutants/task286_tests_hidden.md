# task286 / tests_hidden: 14 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _check(values) -> None:
     for v in values:
-        if isinstance(v, bool) or not isinstance(v, (int, float)):
+        if isinstance(v, bool) and not isinstance(v, (int, float)):
             raise TypeError("values must be int or float")
         if isinstance(v, float) and math.isnan(v):
             raise ValueError("NaN is not allowed")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 def _check(values) -> None:
     for v in values:
         if isinstance(v, bool) or not isinstance(v, (int, float)):
-            raise TypeError("values must be int or float")
+            raise TypeError("XXvalues must be int or floatXX")
         if isinstance(v, float) and math.isnan(v):
             raise ValueError("NaN is not allowed")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     for v in values:
         if isinstance(v, bool) or not isinstance(v, (int, float)):
             raise TypeError("values must be int or float")
-        if isinstance(v, float) and math.isnan(v):
+        if isinstance(v, float) or math.isnan(v):
             raise ValueError("NaN is not allowed")
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         if isinstance(v, bool) or not isinstance(v, (int, float)):
             raise TypeError("values must be int or float")
         if isinstance(v, float) and math.isnan(v):
-            raise ValueError("NaN is not allowed")
+            raise ValueError("XXNaN is not allowedXX")
 
 
 def rank_average(values: list) -> list:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     _check(values)
     n = len(values)
     order = sorted(range(n), key=lambda i: values[i])
-    ranks = [0.0] * n
+    ranks = [1.0] * n
     i = 0
     while i < n:
         j = i
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
 def spearman(x: list, y: list) -> float:
     if len(x) != len(y):
-        raise ValueError("x and y must have the same length")
+        raise ValueError("XXx and y must have the same lengthXX")
     if len(x) < 2:
         raise ValueError("at least two pairs are required")
     rx, ry = rank_average(x), rank_average(y)
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     if len(x) != len(y):
         raise ValueError("x and y must have the same length")
     if len(x) < 2:
-        raise ValueError("at least two pairs are required")
+        raise ValueError("XXat least two pairs are requiredXX")
     rx, ry = rank_average(x), rank_average(y)
     n = len(rx)
     mx, my = sum(rx) / n, sum(ry) / n
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     rx, ry = rank_average(x), rank_average(y)
     n = len(rx)
     mx, my = sum(rx) / n, sum(ry) / n
-    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
+    cov = sum((a + mx) * (b - my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
     if vx == 0 or vy == 0:
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     rx, ry = rank_average(x), rank_average(y)
     n = len(rx)
     mx, my = sum(rx) / n, sum(ry) / n
-    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
+    cov = sum((a - mx) * (b + my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
     if vx == 0 or vy == 0:
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
-    if vx == 0 or vy == 0:
+    if vx == 1 or vy == 0:
         raise ValueError("a constant list has no rank correlation")
     return round(cov / math.sqrt(vx * vy), 12)
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
-    if vx == 0 or vy == 0:
+    if vx == 0 or vy == 1:
         raise ValueError("a constant list has no rank correlation")
     return round(cov / math.sqrt(vx * vy), 12)
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
-    if vx == 0 or vy == 0:
+    if vx == 0 and vy == 0:
         raise ValueError("a constant list has no rank correlation")
     return round(cov / math.sqrt(vx * vy), 12)
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,6 +38,6 @@
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
     if vx == 0 or vy == 0:
-        raise ValueError("a constant list has no rank correlation")
+        raise ValueError("XXa constant list has no rank correlationXX")
     return round(cov / math.sqrt(vx * vy), 12)
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,5 +39,5 @@
     vy = sum((b - my) ** 2 for b in ry)
     if vx == 0 or vy == 0:
         raise ValueError("a constant list has no rank correlation")
-    return round(cov / math.sqrt(vx * vy), 12)
+    return round(cov / math.sqrt(vx * vy), 13)
```
