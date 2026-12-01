# task282 / tests_hidden: 13 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _check_number(x) -> None:
     if isinstance(x, bool) or not isinstance(x, (int, float)):
-        raise TypeError("value must be an int or a float")
+        raise TypeError("XXvalue must be an int or a floatXX")
 
 
 class SparseVector:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
             self[i] = x
 
     def _check_index(self, i) -> None:
-        if isinstance(i, bool) or not isinstance(i, int):
+        if isinstance(i, bool) and not isinstance(i, int):
             raise TypeError("index must be an int")
         if i < 0 or (self.size is not None and i >= self.size):
             raise IndexError(f"index {i} out of range")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
     def _check_index(self, i) -> None:
         if isinstance(i, bool) or not isinstance(i, int):
-            raise TypeError("index must be an int")
+            raise TypeError("XXindex must be an intXX")
         if i < 0 or (self.size is not None and i >= self.size):
             raise IndexError(f"index {i} out of range")
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     def _check_index(self, i) -> None:
         if isinstance(i, bool) or not isinstance(i, int):
             raise TypeError("index must be an int")
-        if i < 0 or (self.size is not None and i >= self.size):
+        if i < 0 or (self.size is not None and i > self.size):
             raise IndexError(f"index {i} out of range")
 
     def __getitem__(self, i: int) -> float:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     def _check_index(self, i) -> None:
         if isinstance(i, bool) or not isinstance(i, int):
             raise TypeError("index must be an int")
-        if i < 0 or (self.size is not None and i >= self.size):
+        if i < 0 and (self.size is not None and i >= self.size):
             raise IndexError(f"index {i} out of range")
 
     def __getitem__(self, i: int) -> float:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         if isinstance(i, bool) or not isinstance(i, int):
             raise TypeError("index must be an int")
         if i < 0 or (self.size is not None and i >= self.size):
-            raise IndexError(f"index {i} out of range")
+            raise IndexError(f"XXindex {i} out of rangeXX")
 
     def __getitem__(self, i: int) -> float:
         self._check_index(i)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         return len(self._data)
 
     def to_dense(self) -> list[float]:
-        length = self.size if self.size is not None else (max(self._data, default=-1) + 1)
+        length = self.size if self.size is not None else (max(self._data, default=-2) + 1)
         return [self._data.get(i, 0.0) for i in range(length)]
 
     @classmethod
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         return len(self._data)
 
     def to_dense(self) -> list[float]:
-        length = self.size if self.size is not None else (max(self._data, default=-1) + 1)
+        length = self.size if self.size is not None else (max(self._data, default=-1) - 1)
         return [self._data.get(i, 0.0) for i in range(length)]
 
     @classmethod
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 
     def _joint_size(self, other: "SparseVector") -> int | None:
         if not isinstance(other, SparseVector):
-            raise TypeError("operand must be a SparseVector")
+            raise TypeError("XXoperand must be a SparseVectorXX")
         if self.size is not None and other.size is not None and self.size != other.size:
             raise ValueError("size mismatch")
         size = self.size if self.size is not None else other.size
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
         if not isinstance(other, SparseVector):
             raise TypeError("operand must be a SparseVector")
         if self.size is not None and other.size is not None and self.size != other.size:
-            raise ValueError("size mismatch")
+            raise ValueError("XXsize mismatchXX")
         size = self.size if self.size is not None else other.size
         if size is not None:
             for v in (self, other):
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         size = self.size if self.size is not None else other.size
         if size is not None:
             for v in (self, other):
-                if v.size is None and any(i >= size for i in v._data):
+                if v.size is None and any(i > size for i in v._data):
                     raise IndexError("unsized operand has an index beyond the result size")
         return size
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,7 +57,7 @@
         if size is not None:
             for v in (self, other):
                 if v.size is None and any(i >= size for i in v._data):
-                    raise IndexError("unsized operand has an index beyond the result size")
+                    raise IndexError("XXunsized operand has an index beyond the result sizeXX")
         return size
 
     def _combine(self, other: "SparseVector", sign: int) -> "SparseVector":
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
 
     def dot(self, other: "SparseVector") -> float:
         self._joint_size(other)
-        return float(sum(x * other._data[i] for i, x in self._data.items() if i in other._data))
+        return float(sum(x / other._data[i] for i, x in self._data.items() if i in other._data))
 
     def norm(self) -> float:
         return math.sqrt(sum(x * x for x in self._data.values()))
```
