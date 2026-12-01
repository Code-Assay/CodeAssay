# task292 / tests: 7 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     def __init__(self) -> None:
         self._heap: list = []      # entries [priority, order, key]
         self._pos: dict = {}       # key -> index in _heap
-        self._counter = 0
+        self._counter = 1
 
     def __len__(self) -> int:
         return len(self._heap)
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         return key in self._pos
 
     def _less(self, i: int, j: int) -> bool:
-        return self._heap[i][:2] < self._heap[j][:2]
+        return self._heap[i][:3] < self._heap[j][:2]
 
     def _swap(self, i: int, j: int) -> None:
         self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         return key in self._pos
 
     def _less(self, i: int, j: int) -> bool:
-        return self._heap[i][:2] < self._heap[j][:2]
+        return self._heap[i][:2] <= self._heap[j][:2]
 
     def _swap(self, i: int, j: int) -> None:
         self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         return key in self._pos
 
     def _less(self, i: int, j: int) -> bool:
-        return self._heap[i][:2] < self._heap[j][:2]
+        return self._heap[i][:2] < self._heap[j][:3]
 
     def _swap(self, i: int, j: int) -> None:
         self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
         if key in self._pos:
             raise KeyError(key)
         self._heap.append([priority, self._counter, key])
-        self._counter += 1
+        self._counter += 2
         self._pos[key] = len(self._heap) - 1
         self._sift_up(len(self._heap) - 1)
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
 
     def peek(self):
         if not self._heap:
-            raise IndexError("peek from an empty queue")
+            raise IndexError("XXpeek from an empty queueXX")
         entry = self._heap[0]
         return entry[2], entry[0]
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -83,6 +83,6 @@
         if key not in self._pos:
             raise KeyError(key)
         if not priority < self._heap[self._pos[key]][0]:
-            raise ValueError("new priority must be smaller")
+            raise ValueError("XXnew priority must be smallerXX")
         self.update(key, priority)
```
