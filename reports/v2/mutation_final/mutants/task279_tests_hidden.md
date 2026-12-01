# task279 / tests_hidden: 18 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
     def __init__(self) -> None:
         self._n = 0
-        self._mean = 0.0
+        self._mean = 1.0
         self._m2 = 0.0
         self._min = None
         self._max = None
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._max = None
 
     def add(self, x: float) -> None:
-        if isinstance(x, bool) or not isinstance(x, (int, float)):
+        if isinstance(x, bool) and not isinstance(x, (int, float)):
             raise TypeError("x must be an int or a float")
         self._n += 1
         delta = x - self._mean
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
     def add(self, x: float) -> None:
         if isinstance(x, bool) or not isinstance(x, (int, float)):
-            raise TypeError("x must be an int or a float")
+            raise TypeError("XXx must be an int or a floatXX")
         self._n += 1
         delta = x - self._mean
         self._mean += delta / self._n
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     @property
     def mean(self) -> float:
         if self._n == 0:
-            raise ValueError("mean of an empty accumulator")
+            raise ValueError("XXmean of an empty accumulatorXX")
         return self._mean
 
     @property
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
     @property
     def variance(self) -> float:
-        return self._m2 / self._n if self._n >= 2 else 0.0
+        return self._m2 / self._n if self._n > 2 else 0.0
 
     @property
     def sample_variance(self) -> float | None:
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
     @property
     def variance(self) -> float:
-        return self._m2 / self._n if self._n >= 2 else 0.0
+        return self._m2 / self._n if self._n >= 3 else 0.0
 
     @property
     def sample_variance(self) -> float | None:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
     @property
     def sample_variance(self) -> float | None:
-        return self._m2 / (self._n - 1) if self._n >= 2 else None
+        return self._m2 / (self._n - 1) if self._n > 2 else None
 
     @property
     def std(self) -> float:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
     @property
     def sample_variance(self) -> float | None:
-        return self._m2 / (self._n - 1) if self._n >= 2 else None
+        return self._m2 / (self._n - 1) if self._n >= 3 else None
 
     @property
     def std(self) -> float:
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     @property
     def min(self) -> float:
         if self._n == 0:
-            raise ValueError("min of an empty accumulator")
+            raise ValueError("XXmin of an empty accumulatorXX")
         return self._min
 
     @property
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
     @property
     def max(self) -> float:
         if self._n == 0:
-            raise ValueError("max of an empty accumulator")
+            raise ValueError("XXmax of an empty accumulatorXX")
         return self._max
 
     def merge(self, other: "RunningStats") -> "RunningStats":
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,7 +57,7 @@
 
     def merge(self, other: "RunningStats") -> "RunningStats":
         if not isinstance(other, RunningStats):
-            raise TypeError("other must be a RunningStats")
+            raise TypeError("XXother must be a RunningStatsXX")
         merged = RunningStats()
         merged._n = self._n + other._n
         if merged._n == 0:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
         merged._n = self._n + other._n
         if merged._n == 0:
             return merged
-        delta = other._mean - self._mean
+        delta = other._mean + self._mean
         merged._mean = self._mean + delta * other._n / merged._n
         merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
         lows = [s._min for s in (self, other) if s._n]
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         if merged._n == 0:
             return merged
         delta = other._mean - self._mean
-        merged._mean = self._mean + delta * other._n / merged._n
+        merged._mean = self._mean - delta * other._n / merged._n
         merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
         lows = [s._min for s in (self, other) if s._n]
         highs = [s._max for s in (self, other) if s._n]
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         if merged._n == 0:
             return merged
         delta = other._mean - self._mean
-        merged._mean = self._mean + delta * other._n / merged._n
+        merged._mean = self._mean + delta * other._n * merged._n
         merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
         lows = [s._min for s in (self, other) if s._n]
         highs = [s._max for s in (self, other) if s._n]
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             return merged
         delta = other._mean - self._mean
         merged._mean = self._mean + delta * other._n / merged._n
-        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
+        merged._m2 = self._m2 - other._m2 + delta * delta * self._n * other._n / merged._n
         lows = [s._min for s in (self, other) if s._n]
         highs = [s._max for s in (self, other) if s._n]
         merged._min, merged._max = min(lows), max(highs)
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             return merged
         delta = other._mean - self._mean
         merged._mean = self._mean + delta * other._n / merged._n
-        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
+        merged._m2 = self._m2 + other._m2 - delta * delta * self._n * other._n / merged._n
         lows = [s._min for s in (self, other) if s._n]
         highs = [s._max for s in (self, other) if s._n]
         merged._min, merged._max = min(lows), max(highs)
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             return merged
         delta = other._mean - self._mean
         merged._mean = self._mean + delta * other._n / merged._n
-        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
+        merged._m2 = self._m2 + other._m2 + delta / delta * self._n * other._n / merged._n
         lows = [s._min for s in (self, other) if s._n]
         highs = [s._max for s in (self, other) if s._n]
         merged._min, merged._max = min(lows), max(highs)
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             return merged
         delta = other._mean - self._mean
         merged._mean = self._mean + delta * other._n / merged._n
-        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n / merged._n
+        merged._m2 = self._m2 + other._m2 + delta * delta * self._n * other._n * merged._n
         lows = [s._min for s in (self, other) if s._n]
         highs = [s._max for s in (self, other) if s._n]
         merged._min, merged._max = min(lows), max(highs)
```
