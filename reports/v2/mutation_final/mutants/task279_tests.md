# task279 / tests: 6 surviving mutants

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
