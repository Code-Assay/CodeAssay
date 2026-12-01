# task412 / tests: 13 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 class Interpolator:
     def __init__(self, points: list, extrapolate: bool = False):
         if not isinstance(points, list) or len(points) < 2:
-            raise TypeError("points must be a list of at least two (x, y) pairs")
+            raise TypeError("XXpoints must be a list of at least two (x, y) pairsXX")
         for pair in points:
             if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(v) for v in pair):
                 raise TypeError("each point must be an (x, y) pair of numbers")
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             raise TypeError("points must be a list of at least two (x, y) pairs")
         for pair in points:
             if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(v) for v in pair):
-                raise TypeError("each point must be an (x, y) pair of numbers")
+                raise TypeError("XXeach point must be an (x, y) pair of numbersXX")
         ordered = sorted(points, key=lambda p: p[0])
         self._xs = [float(p[0]) for p in ordered]
         self._ys = [float(p[1]) for p in ordered]
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         self._xs = [float(p[0]) for p in ordered]
         self._ys = [float(p[1]) for p in ordered]
         if any(not math.isfinite(v) for v in self._xs + self._ys):
-            raise ValueError("coordinates must be finite")
+            raise ValueError("XXcoordinates must be finiteXX")
         for i in range(1, len(self._xs)):
             if self._xs[i] == self._xs[i - 1]:
                 raise ValueError("x values must be distinct as floats")
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
             raise ValueError("coordinates must be finite")
         for i in range(1, len(self._xs)):
             if self._xs[i] == self._xs[i - 1]:
-                raise ValueError("x values must be distinct as floats")
+                raise ValueError("XXx values must be distinct as floatsXX")
         self.extrapolate = extrapolate
 
     @property
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
     def _evaluate(keys: list, values: list, at: float, extrapolate: bool) -> float:
         if at < keys[0] or at > keys[-1]:
             if not extrapolate:
-                raise ValueError(f"{at} is outside the table range")
+                raise ValueError(f"XX{at} is outside the table rangeXX")
             i = 1 if at < keys[0] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         if at < keys[0] or at > keys[-1]:
             if not extrapolate:
                 raise ValueError(f"{at} is outside the table range")
-            i = 1 if at < keys[0] else len(keys) - 1
+            i = 1 if at <= keys[0] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
             if i < len(keys) and keys[i] == at:
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         if at < keys[0] or at > keys[-1]:
             if not extrapolate:
                 raise ValueError(f"{at} is outside the table range")
-            i = 1 if at < keys[0] else len(keys) - 1
+            i = 1 if at < keys[1] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
             if i < len(keys) and keys[i] == at:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             i = 1 if at < keys[0] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
-            if i < len(keys) and keys[i] == at:
+            if i <= len(keys) and keys[i] == at:
                 return values[i]
         x0, x1 = keys[i - 1], keys[i]
         y0, y1 = values[i - 1], values[i]
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
     def __call__(self, x) -> float:
         if not _number(x):
-            raise TypeError("x must be a number")
+            raise TypeError("XXx must be a numberXX")
         if not math.isfinite(x):
             raise ValueError("x must be finite")
         return self._evaluate(self._xs, self._ys, float(x), self.extrapolate)
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         if not _number(x):
             raise TypeError("x must be a number")
         if not math.isfinite(x):
-            raise ValueError("x must be finite")
+            raise ValueError("XXx must be finiteXX")
         return self._evaluate(self._xs, self._ys, float(x), self.extrapolate)
 
     def inverse(self, y) -> float:
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
 
     def inverse(self, y) -> float:
         if not _number(y):
-            raise TypeError("y must be a number")
+            raise TypeError("XXy must be a numberXX")
         if not math.isfinite(y):
             raise ValueError("y must be finite")
         increasing = all(self._ys[i] < self._ys[i + 1] for i in range(len(self._ys) - 1))
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         if not _number(y):
             raise TypeError("y must be a number")
         if not math.isfinite(y):
-            raise ValueError("y must be finite")
+            raise ValueError("XXy must be finiteXX")
         increasing = all(self._ys[i] < self._ys[i + 1] for i in range(len(self._ys) - 1))
         decreasing = all(self._ys[i] > self._ys[i + 1] for i in range(len(self._ys) - 1))
         if not (increasing or decreasing):
```

## mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         increasing = all(self._ys[i] < self._ys[i + 1] for i in range(len(self._ys) - 1))
         decreasing = all(self._ys[i] > self._ys[i + 1] for i in range(len(self._ys) - 1))
         if not (increasing or decreasing):
-            raise ValueError("inverse needs strictly monotonic y values")
+            raise ValueError("XXinverse needs strictly monotonic y valuesXX")
         keys, values = self._ys, self._xs
         if decreasing:
             keys, values = keys[::-1], values[::-1]
```
