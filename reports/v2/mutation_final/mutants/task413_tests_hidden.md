# task413 / tests_hidden: 20 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def percentile(values: list, p: float) -> float:
-    if not isinstance(values, list) or any(not _number(v) for v in values):
+    if not isinstance(values, list) and any(not _number(v) for v in values):
         raise TypeError("values must be a list of numbers")
     if not values:
         raise ValueError("values must not be empty")
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def percentile(values: list, p: float) -> float:
     if not isinstance(values, list) or any(not _number(v) for v in values):
-        raise TypeError("values must be a list of numbers")
+        raise TypeError("XXvalues must be a list of numbersXX")
     if not values:
         raise ValueError("values must not be empty")
     if any(math.isnan(v) for v in values):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if not isinstance(values, list) or any(not _number(v) for v in values):
         raise TypeError("values must be a list of numbers")
     if not values:
-        raise ValueError("values must not be empty")
+        raise ValueError("XXvalues must not be emptyXX")
     if any(math.isnan(v) for v in values):
         raise ValueError("values must not contain NaN")
     if not _number(p) or p < 0 or p > 100:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if not values:
         raise ValueError("values must not be empty")
     if any(math.isnan(v) for v in values):
-        raise ValueError("values must not contain NaN")
+        raise ValueError("XXvalues must not contain NaNXX")
     if not _number(p) or p < 0 or p > 100:
         raise ValueError("p must be a number in 0..100")
     data = sorted(values)
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError("values must not be empty")
     if any(math.isnan(v) for v in values):
         raise ValueError("values must not contain NaN")
-    if not _number(p) or p < 0 or p > 100:
+    if not _number(p) or p < 0 or p > 101:
         raise ValueError("p must be a number in 0..100")
     data = sorted(values)
     rank = (len(data) - 1) * p / 100
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError("values must not be empty")
     if any(math.isnan(v) for v in values):
         raise ValueError("values must not contain NaN")
-    if not _number(p) or p < 0 or p > 100:
+    if not _number(p) and p < 0 or p > 100:
         raise ValueError("p must be a number in 0..100")
     data = sorted(values)
     rank = (len(data) - 1) * p / 100
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     if any(math.isnan(v) for v in values):
         raise ValueError("values must not contain NaN")
     if not _number(p) or p < 0 or p > 100:
-        raise ValueError("p must be a number in 0..100")
+        raise ValueError("XXp must be a number in 0..100XX")
     data = sorted(values)
     rank = (len(data) - 1) * p / 100
     lower = math.floor(rank)
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     upper = min(lower + 1, len(data) - 1)
     frac = rank - lower
     low, high = data[lower], data[upper]
-    if frac == 0:
+    if frac == 1:
         return float(low)
     diff = high - low
     if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if frac == 0:
         return float(low)
     diff = high - low
-    if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
+    if math.isinf(diff) or math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
         return float(low * (1 - frac) + high * frac)
     return float(low + diff * frac)
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     diff = high - low
     if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
-        return float(low * (1 - frac) + high * frac)
+        return float(low / (1 - frac) + high * frac)
     return float(low + diff * frac)
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     diff = high - low
     if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
-        return float(low * (1 - frac) + high * frac)
+        return float(low * (2 - frac) + high * frac)
     return float(low + diff * frac)
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     diff = high - low
     if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
-        return float(low * (1 - frac) + high * frac)
+        return float(low * (1 + frac) + high * frac)
     return float(low + diff * frac)
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     diff = high - low
     if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
-        return float(low * (1 - frac) + high * frac)
+        return float(low * (1 - frac) - high * frac)
     return float(low + diff * frac)
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     diff = high - low
     if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
-        return float(low * (1 - frac) + high * frac)
+        return float(low * (1 - frac) + high / frac)
     return float(low + diff * frac)
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 def grouped_percentiles(rows: list, group: str, value: str, percentiles: list) -> dict:
     if not isinstance(rows, list) or not isinstance(percentiles, list):
-        raise TypeError("rows and percentiles must be lists")
+        raise TypeError("XXrows and percentiles must be listsXX")
     if not rows or not percentiles:
         raise ValueError("rows and percentiles must not be empty")
     buckets = {}
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     if not isinstance(rows, list) or not isinstance(percentiles, list):
         raise TypeError("rows and percentiles must be lists")
     if not rows or not percentiles:
-        raise ValueError("rows and percentiles must not be empty")
+        raise ValueError("XXrows and percentiles must not be emptyXX")
     buckets = {}
     for row in rows:
         key = row[group]
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         key = row[group]
         val = row[value]
         if not isinstance(key, str):
-            raise TypeError("group values must be str")
+            raise TypeError("XXgroup values must be strXX")
         if not _number(val):
             raise TypeError("values must be numbers")
         buckets.setdefault(key, []).append(val)
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         if not isinstance(key, str):
             raise TypeError("group values must be str")
         if not _number(val):
-            raise TypeError("values must be numbers")
+            raise TypeError("XXvalues must be numbersXX")
         buckets.setdefault(key, []).append(val)
     for p in percentiles:
         if not _number(p) or p < 0 or p > 100:
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
             raise TypeError("values must be numbers")
         buckets.setdefault(key, []).append(val)
     for p in percentiles:
-        if not _number(p) or p < 0 or p > 100:
+        if not _number(p) or p < 0 or p > 101:
             raise ValueError("percentiles must be numbers in 0..100")
     return {
         key: {p: percentile(buckets[key], p) for p in percentiles}
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
         buckets.setdefault(key, []).append(val)
     for p in percentiles:
         if not _number(p) or p < 0 or p > 100:
-            raise ValueError("percentiles must be numbers in 0..100")
+            raise ValueError("XXpercentiles must be numbers in 0..100XX")
     return {
         key: {p: percentile(buckets[key], p) for p in percentiles}
         for key in sorted(buckets)
```
