# task288 / tests_hidden: 19 surviving mutants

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

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if not isinstance(samples, list) or not samples:
             raise ValueError("samples must be a non-empty list")
         for s in samples:
-            if isinstance(s, bool) or not isinstance(s, (int, float)):
+            if isinstance(s, bool) and not isinstance(s, (int, float)):
                 raise TypeError("samples must be int or float")
             if isinstance(s, float) and math.isnan(s):
                 raise ValueError("NaN sample")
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

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         return bisect.bisect_right(self._sorted, x) / self.n
 
     def sf(self, x) -> float:
-        return 1 - self.cdf(x)
+        return 2 - self.cdf(x)
 
     def quantile(self, q) -> float:
         if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         return bisect.bisect_right(self._sorted, x) / self.n
 
     def sf(self, x) -> float:
-        return 1 - self.cdf(x)
+        return 1 + self.cdf(x)
 
     def quantile(self, q) -> float:
         if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         return 1 - self.cdf(x)
 
     def quantile(self, q) -> float:
-        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
+        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 < q <= 1:
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         return 1 - self.cdf(x)
 
     def quantile(self, q) -> float:
-        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
+        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q < 1:
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         return 1 - self.cdf(x)
 
     def quantile(self, q) -> float:
-        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 1:
+        if isinstance(q, bool) or not isinstance(q, (int, float)) or not 0 <= q <= 2:
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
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

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         if lo >= self.n - 1:
             return float(self._sorted[-1])
         frac = p - lo
-        if frac == 0:
+        if frac == 1:
             return float(self._sorted[lo])
         return self._sorted[lo] + frac * (self._sorted[lo + 1] - self._sorted[lo])
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     def ecdf_points(self) -> list:
         points = []
         for i, value in enumerate(self._sorted):
-            if i + 1 == self.n or self._sorted[i + 1] != value:
+            if i + 1 == self.n or self._sorted[i - 1] != value:
                 points.append((value, (i + 1) / self.n))
         return points
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,6 @@
                 points.append((value, (i + 1) / self.n))
         return points
 
-    @property
     def min(self):
         return self._sorted[0]
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
 
     @property
     def min(self):
-        return self._sorted[0]
+        return self._sorted[1]
 
     @property
     def max(self):
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,6 @@
     def min(self):
         return self._sorted[0]
 
-    @property
     def max(self):
         return self._sorted[-1]
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 
     @property
     def max(self):
-        return self._sorted[-1]
+        return self._sorted[+1]
 
     @property
     def mean(self) -> float:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 
     @property
     def max(self):
-        return self._sorted[-1]
+        return self._sorted[-2]
 
     @property
     def mean(self) -> float:
```
