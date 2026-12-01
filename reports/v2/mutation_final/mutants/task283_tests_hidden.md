# task283 / tests_hidden: 7 surviving mutants

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def rank(values: list, method: str = "average", descending: bool = False) -> list:
     if method not in METHODS:
-        raise ValueError(f"unknown method: {method!r}")
+        raise ValueError(f"XXunknown method: {method!r}XX")
     for v in values:
         if isinstance(v, bool) or not isinstance(v, (int, float)):
             raise TypeError("values must be int or float")
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if method not in METHODS:
         raise ValueError(f"unknown method: {method!r}")
     for v in values:
-        if isinstance(v, bool) or not isinstance(v, (int, float)):
+        if isinstance(v, bool) and not isinstance(v, (int, float)):
             raise TypeError("values must be int or float")
         if isinstance(v, float) and math.isnan(v):
             raise ValueError("NaN is not rankable")
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         raise ValueError(f"unknown method: {method!r}")
     for v in values:
         if isinstance(v, bool) or not isinstance(v, (int, float)):
-            raise TypeError("values must be int or float")
+            raise TypeError("XXvalues must be int or floatXX")
         if isinstance(v, float) and math.isnan(v):
             raise ValueError("NaN is not rankable")
     n = len(values)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         if isinstance(v, bool) or not isinstance(v, (int, float)):
             raise TypeError("values must be int or float")
         if isinstance(v, float) and math.isnan(v):
-            raise ValueError("NaN is not rankable")
+            raise ValueError("XXNaN is not rankableXX")
     n = len(values)
     order = sorted(range(n), key=lambda i: (-values[i] if descending else values[i], i))
     ranks: list = [0] * n
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             raise ValueError("NaN is not rankable")
     n = len(values)
     order = sorted(range(n), key=lambda i: (-values[i] if descending else values[i], i))
-    ranks: list = [0] * n
+    ranks: list = [1] * n
     position = 0
     dense = 0
     while position < n:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     ranks: list = [0] * n
     position = 0
     dense = 0
-    while position < n:
+    while position <= n:
         end = position
         while end + 1 < n and values[order[end + 1]] == values[order[position]]:
             end += 1
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         while end + 1 < n and values[order[end + 1]] == values[order[position]]:
             end += 1
         dense += 1
-        for offset, idx in enumerate(order[position:end + 1]):
+        for offset, idx in enumerate(order[position:end + 2]):
             if method == "average":
                 ranks[idx] = (position + 1 + end + 1) / 2
             elif method == "min":
```
