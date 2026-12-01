# task291 / tests_hidden: 13 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
     def __init__(self, size: int) -> None:
         if isinstance(size, bool) or not isinstance(size, int) or size < 1:
-            raise ValueError("size must be an int >= 1")
+            raise ValueError("XXsize must be an int >= 1XX")
         self._n = size
         self._tree = [0] * (size + 1)
         self._values = [0] * size
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
         if isinstance(size, bool) or not isinstance(size, int) or size < 1:
             raise ValueError("size must be an int >= 1")
         self._n = size
-        self._tree = [0] * (size + 1)
+        self._tree = [0] * (size + 2)
         self._values = [0] * size
         self._top = 1
         while self._top * 2 <= size:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         self._n = size
         self._tree = [0] * (size + 1)
         self._values = [0] * size
-        self._top = 1
+        self._top = 2
         while self._top * 2 <= size:
             self._top *= 2
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         self._tree = [0] * (size + 1)
         self._values = [0] * size
         self._top = 1
-        while self._top * 2 <= size:
+        while self._top / 2 <= size:
             self._top *= 2
 
     def _check(self, index: int) -> None:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         self._tree = [0] * (size + 1)
         self._values = [0] * size
         self._top = 1
-        while self._top * 2 <= size:
+        while self._top * 2 < size:
             self._top *= 2
 
     def _check(self, index: int) -> None:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             self._top *= 2
 
     def _check(self, index: int) -> None:
-        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
+        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index <= self._n:
             raise IndexError("index out of range")
 
     def get(self, index: int):
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             self._top *= 2
 
     def _check(self, index: int) -> None:
-        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
+        if isinstance(index, bool) and not isinstance(index, int) or not 0 <= index < self._n:
             raise IndexError("index out of range")
 
     def get(self, index: int):
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
     def _check(self, index: int) -> None:
         if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
-            raise IndexError("index out of range")
+            raise IndexError("XXindex out of rangeXX")
 
     def get(self, index: int):
         self._check(index)
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     def add(self, index: int, delta) -> None:
         self._check(index)
         if self._values[index] + delta < 0:
-            raise ValueError("element would become negative")
+            raise ValueError("XXelement would become negativeXX")
         self._values[index] += delta
         i = index + 1
         while i <= self._n:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         self._check(lo)
         self._check(hi)
         if lo > hi:
-            raise ValueError("lo must not exceed hi")
+            raise ValueError("XXlo must not exceed hiXX")
         return self.prefix_sum(hi) - (self.prefix_sum(lo - 1) if lo else 0)
 
     @property
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
     @property
     def total(self):
-        return self.prefix_sum(self._n - 1)
+        return self.prefix_sum(self._n - 2)
 
     def lower_bound(self, target) -> int:
         if target <= 0:
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         return self.prefix_sum(self._n - 1)
 
     def lower_bound(self, target) -> int:
-        if target <= 0:
+        if target < 0:
             return 0
         pos = 0
         step = self._top
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,5 +60,5 @@
                 pos = nxt
                 target -= self._tree[nxt]
             step //= 2
-        return pos if pos < self._n else self._n
+        return pos if pos <= self._n else self._n
```
