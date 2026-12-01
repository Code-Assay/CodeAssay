# task290 / tests_hidden: 20 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
     def __init__(self, values: list) -> None:
         if not isinstance(values, list) or not values:
-            raise ValueError("values must be a non-empty list")
+            raise ValueError("XXvalues must be a non-empty listXX")
         for v in values:
             if isinstance(v, bool) or not isinstance(v, (int, float)):
                 raise TypeError("values must be numbers")
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
         if not isinstance(values, list) or not values:
             raise ValueError("values must be a non-empty list")
         for v in values:
-            if isinstance(v, bool) or not isinstance(v, (int, float)):
+            if isinstance(v, bool) and not isinstance(v, (int, float)):
                 raise TypeError("values must be numbers")
         self._n = len(values)
         self._size = 1
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
             raise ValueError("values must be a non-empty list")
         for v in values:
             if isinstance(v, bool) or not isinstance(v, (int, float)):
-                raise TypeError("values must be numbers")
+                raise TypeError("XXvalues must be numbersXX")
         self._n = len(values)
         self._size = 1
         while self._size < self._n:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
             if isinstance(v, bool) or not isinstance(v, (int, float)):
                 raise TypeError("values must be numbers")
         self._n = len(values)
-        self._size = 1
+        self._size = 2
         while self._size < self._n:
             self._size *= 2
         self._tree = [0] * (2 * self._size)
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
                 raise TypeError("values must be numbers")
         self._n = len(values)
         self._size = 1
-        while self._size < self._n:
+        while self._size <= self._n:
             self._size *= 2
         self._tree = [0] * (2 * self._size)
         self._tree[self._size:self._size + self._n] = values
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         self._size = 1
         while self._size < self._n:
             self._size *= 2
-        self._tree = [0] * (2 * self._size)
+        self._tree = [0] * (3 * self._size)
         self._tree[self._size:self._size + self._n] = values
         for i in range(self._size - 1, 0, -1):
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         while self._size < self._n:
             self._size *= 2
         self._tree = [0] * (2 * self._size)
-        self._tree[self._size:self._size + self._n] = values
+        self._tree[self._size:self._size - self._n] = values
         for i in range(self._size - 1, 0, -1):
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
 
     def _check(self, index: int) -> None:
-        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
+        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index <= self._n:
             raise IndexError("index out of range")
 
     def set(self, index: int, value) -> None:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
 
     def _check(self, index: int) -> None:
-        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
+        if isinstance(index, bool) and not isinstance(index, int) or not 0 <= index < self._n:
             raise IndexError("index out of range")
 
     def set(self, index: int, value) -> None:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
     def _check(self, index: int) -> None:
         if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
-            raise IndexError("index out of range")
+            raise IndexError("XXindex out of rangeXX")
 
     def set(self, index: int, value) -> None:
         self._check(index)
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 
     def set(self, index: int, value) -> None:
         self._check(index)
-        if isinstance(value, bool) or not isinstance(value, (int, float)):
+        if isinstance(value, bool) and not isinstance(value, (int, float)):
             raise TypeError("value must be a number")
         i = index + self._size
         self._tree[i] = value
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     def set(self, index: int, value) -> None:
         self._check(index)
         if isinstance(value, bool) or not isinstance(value, (int, float)):
-            raise TypeError("value must be a number")
+            raise TypeError("XXvalue must be a numberXX")
         i = index + self._size
         self._tree[i] = value
         i //= 2
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
             i //= 2
 
     def add(self, index: int, delta) -> None:
-        if isinstance(delta, bool) or not isinstance(delta, (int, float)):
+        if isinstance(delta, bool) or  isinstance(delta, (int, float)):
             raise TypeError("delta must be a number")
         self.set(index, self.get(index) + delta)
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
     def add(self, index: int, delta) -> None:
         if isinstance(delta, bool) or not isinstance(delta, (int, float)):
-            raise TypeError("delta must be a number")
+            raise TypeError("XXdelta must be a numberXX")
         self.set(index, self.get(index) + delta)
 
     def get(self, index: int):
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     def add(self, index: int, delta) -> None:
         if isinstance(delta, bool) or not isinstance(delta, (int, float)):
             raise TypeError("delta must be a number")
-        self.set(index, self.get(index) + delta)
+        self.set(index, self.get(index) - delta)
 
     def get(self, index: int):
         self._check(index)
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 
     def get(self, index: int):
         self._check(index)
-        return self._tree[index + self._size]
+        return self._tree[index - self._size]
 
     def query(self, lo: int, hi: int):
         for bound in (lo, hi):
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def query(self, lo: int, hi: int):
         for bound in (lo, hi):
             if isinstance(bound, bool) or not isinstance(bound, int):
-                raise ValueError("lo and hi must be ints")
+                raise ValueError("XXlo and hi must be intsXX")
         if lo > hi or lo < 0 or hi > self._n:
             raise ValueError("invalid range")
         total = 0
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         for bound in (lo, hi):
             if isinstance(bound, bool) or not isinstance(bound, int):
                 raise ValueError("lo and hi must be ints")
-        if lo > hi or lo < 0 or hi > self._n:
+        if lo > hi and lo < 0 or hi > self._n:
             raise ValueError("invalid range")
         total = 0
         lo += self._size
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
             if isinstance(bound, bool) or not isinstance(bound, int):
                 raise ValueError("lo and hi must be ints")
         if lo > hi or lo < 0 or hi > self._n:
-            raise ValueError("invalid range")
+            raise ValueError("XXinvalid rangeXX")
         total = 0
         lo += self._size
         hi += self._size
```

## mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         while lo < hi:
             if lo & 1:
                 total += self._tree[lo]
-                lo += 1
+                lo += 2
             if hi & 1:
                 hi -= 1
                 total += self._tree[hi]
```
