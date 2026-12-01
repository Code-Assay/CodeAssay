# task288 / tests: 6 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
     def __init__(self, samples: list) -> None:
         if not isinstance(samples, list) or not samples:
-            raise ValueError("samples must be a non-empty list")
+            raise ValueError("XXsamples must be a non-empty listXX")
         for s in samples:
             if isinstance(s, bool) or not isinstance(s, (int, float)):
                 raise TypeError("samples must be int or float")
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
             raise ValueError("samples must be a non-empty list")
         for s in samples:
             if isinstance(s, bool) or not isinstance(s, (int, float)):
-                raise TypeError("samples must be int or float")
+                raise TypeError("XXsamples must be int or floatXX")
             if isinstance(s, float) and math.isnan(s):
                 raise ValueError("NaN sample")
         self._sorted = sorted(samples)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             if isinstance(s, bool) or not isinstance(s, (int, float)):
                 raise TypeError("samples must be int or float")
             if isinstance(s, float) and math.isnan(s):
-                raise ValueError("NaN sample")
+                raise ValueError("XXNaN sampleXX")
         self._sorted = sorted(samples)
         self.n = len(samples)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 
     def quantile(self, q) -> float:
         if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
-            raise ValueError("q must be in [0, 1]")
+            raise ValueError("XXq must be in [0, 1]XX")
         p = (self.n - 1) * q
         lo = math.floor(p)
         if lo >= self.n - 1:
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
-        if lo >= self.n - 1:
+        if lo > self.n - 1:
             return float(self._sorted[-1])
         frac = p - lo
         if frac == 0:
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
-        if lo >= self.n - 1:
+        if lo >= self.n + 1:
             return float(self._sorted[-1])
         frac = p - lo
         if frac == 0:
```
