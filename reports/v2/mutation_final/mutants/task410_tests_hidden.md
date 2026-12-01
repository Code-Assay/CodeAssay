# task410 / tests_hidden: 7 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 class RollingStats:
     def __init__(self, window: int):
         if isinstance(window, bool) or not isinstance(window, int) or window < 1:
-            raise ValueError("window must be an int >= 1")
+            raise ValueError("XXwindow must be an int >= 1XX")
         self.window = window
         self._values = deque()
         self._min = deque()  # (index, value) increasing values
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._max = deque()  # (index, value) decreasing values
         self._sum = 0.0
         self._sum_sq = 0.0
-        self._pushed = 0
+        self._pushed = 1
 
     def push(self, x) -> None:
         if isinstance(x, bool) or not isinstance(x, (int, float)):
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
     def push(self, x) -> None:
         if isinstance(x, bool) or not isinstance(x, (int, float)):
-            raise TypeError("x must be a number")
+            raise TypeError("XXx must be a numberXX")
         if not math.isfinite(x):
             raise ValueError("x must be finite")
         index = self._pushed
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         if isinstance(x, bool) or not isinstance(x, (int, float)):
             raise TypeError("x must be a number")
         if not math.isfinite(x):
-            raise ValueError("x must be finite")
+            raise ValueError("XXx must be finiteXX")
         index = self._pushed
         self._pushed += 1
         self._values.append(x)
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
             self._sum -= old
             self._sum_sq -= old * old
         oldest = index - self.window
-        while self._min and self._min[-1][1] >= x:
+        while self._min and self._min[-1][1] > x:
             self._min.pop()
         self._min.append((index, x))
         while self._max and self._max[-1][1] <= x:
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
         while self._min and self._min[-1][1] >= x:
             self._min.pop()
         self._min.append((index, x))
-        while self._max and self._max[-1][1] <= x:
+        while self._max and self._max[-1][1] < x:
             self._max.pop()
         self._max.append((index, x))
         while self._min[0][0] <= oldest:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 
     def _require(self) -> None:
         if not self._values:
-            raise ValueError("no values held")
+            raise ValueError("XXno values heldXX")
 
     @property
     def count(self) -> int:
```
