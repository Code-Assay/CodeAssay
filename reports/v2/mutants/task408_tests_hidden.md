# task408 / tests_hidden: 14 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     if not isinstance(values, list) or any(
         isinstance(v, bool) or not isinstance(v, (int, float)) for v in values
     ):
-        raise TypeError("values must be a list of int or float")
+        raise TypeError("XXvalues must be a list of int or floatXX")
     if not values:
         raise ValueError("values must not be empty")
     if any(not math.isfinite(v) for v in values):
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     ):
         raise TypeError("values must be a list of int or float")
     if not values:
-        raise ValueError("values must not be empty")
+        raise ValueError("XXvalues must not be emptyXX")
     if any(not math.isfinite(v) for v in values):
         raise ValueError("values must be finite")
     return sorted(float(v) for v in values)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if not values:
         raise ValueError("values must not be empty")
     if any(not math.isfinite(v) for v in values):
-        raise ValueError("values must be finite")
+        raise ValueError("XXvalues must be finiteXX")
     return sorted(float(v) for v in values)
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
 def quantile_bins(values: list, k: int) -> list:
     data = _check_values(values)
-    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
+    if isinstance(k, bool) or not isinstance(k, int) or k <= 1:
         raise ValueError("k must be an int >= 1")
     if k > len(set(data)):
         raise ValueError("k must not exceed the number of distinct values")
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
 def quantile_bins(values: list, k: int) -> list:
     data = _check_values(values)
-    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
+    if isinstance(k, bool) or not isinstance(k, int) or k < 2:
         raise ValueError("k must be an int >= 1")
     if k > len(set(data)):
         raise ValueError("k must not exceed the number of distinct values")
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 def quantile_bins(values: list, k: int) -> list:
     data = _check_values(values)
     if isinstance(k, bool) or not isinstance(k, int) or k < 1:
-        raise ValueError("k must be an int >= 1")
+        raise ValueError("XXk must be an int >= 1XX")
     if k > len(set(data)):
         raise ValueError("k must not exceed the number of distinct values")
     edges = [_quantile(data, i / k) for i in range(k + 1)]
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if isinstance(k, bool) or not isinstance(k, int) or k < 1:
         raise ValueError("k must be an int >= 1")
     if k > len(set(data)):
-        raise ValueError("k must not exceed the number of distinct values")
+        raise ValueError("XXk must not exceed the number of distinct valuesXX")
     edges = [_quantile(data, i / k) for i in range(k + 1)]
     return [(edges[i - 1], edges[i]) for i in range(1, k + 1)]
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
     if not isinstance(bins, list) or not bins or any(
         not isinstance(b, tuple) or len(b) != 2 for b in bins
     ):
-        raise ValueError("bins must be a non-empty list of pairs")
+        raise ValueError("XXbins must be a non-empty list of pairsXX")
     edges = [bins[0][0]] + [b[1] for b in bins]
     if any(b[0] != edges[i] for i, b in enumerate(bins)) or any(
         edges[i] > edges[i + 1] for i in range(len(edges) - 1)
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         raise ValueError("bins must be a non-empty list of pairs")
     edges = [bins[0][0]] + [b[1] for b in bins]
     if any(b[0] != edges[i] for i, b in enumerate(bins)) or any(
-        edges[i] > edges[i + 1] for i in range(len(edges) - 1)
+        edges[i] >= edges[i + 1] for i in range(len(edges) - 1)
     ):
         raise ValueError("bins must be contiguous and in non-decreasing order")
     result = []
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     if any(b[0] != edges[i] for i, b in enumerate(bins)) or any(
         edges[i] > edges[i + 1] for i in range(len(edges) - 1)
     ):
-        raise ValueError("bins must be contiguous and in non-decreasing order")
+        raise ValueError("XXbins must be contiguous and in non-decreasing orderXX")
     result = []
     for value in values:
         if not math.isfinite(value):
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     result = []
     for value in values:
         if not math.isfinite(value):
-            raise ValueError(f"value {value} is not finite")
+            raise ValueError(f"XXvalue {value} is not finiteXX")
         if value < edges[0] or value > edges[-1]:
             raise ValueError(f"value {value} is outside the bins")
         if value == edges[-1]:
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     for value in values:
         if not math.isfinite(value):
             raise ValueError(f"value {value} is not finite")
-        if value < edges[0] or value > edges[-1]:
+        if value < edges[0] and value > edges[-1]:
             raise ValueError(f"value {value} is outside the bins")
         if value == edges[-1]:
             result.append(len(bins) - 1)
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
         if not math.isfinite(value):
             raise ValueError(f"value {value} is not finite")
         if value < edges[0] or value > edges[-1]:
-            raise ValueError(f"value {value} is outside the bins")
+            raise ValueError(f"XXvalue {value} is outside the binsXX")
         if value == edges[-1]:
             result.append(len(bins) - 1)
             continue
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
             raise ValueError(f"value {value} is outside the bins")
         if value == edges[-1]:
             result.append(len(bins) - 1)
-            continue
+            break
         for index, b in enumerate(bins):
             if value < b[1]:
                 result.append(index)
```
