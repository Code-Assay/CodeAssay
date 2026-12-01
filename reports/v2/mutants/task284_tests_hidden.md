# task284 / tests_hidden: 10 surviving mutants

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
     @staticmethod
     def _check(x) -> None:
-        if isinstance(x, bool) or not isinstance(x, (int, float)) or (isinstance(x, float) and math.isnan(x)):
+        if isinstance(x, bool) or not isinstance(x, (int, float)) or (isinstance(x, float) or math.isnan(x)):
             raise ValueError("value must be a non-NaN number")
 
     @staticmethod
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
     @staticmethod
     def _check(x) -> None:
-        if isinstance(x, bool) or not isinstance(x, (int, float)) or (isinstance(x, float) and math.isnan(x)):
+        if isinstance(x, bool) and not isinstance(x, (int, float)) or (isinstance(x, float) and math.isnan(x)):
             raise ValueError("value must be a non-NaN number")
 
     @staticmethod
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     @staticmethod
     def _check(x) -> None:
         if isinstance(x, bool) or not isinstance(x, (int, float)) or (isinstance(x, float) and math.isnan(x)):
-            raise ValueError("value must be a non-NaN number")
+            raise ValueError("XXvalue must be a non-NaN numberXX")
 
     @staticmethod
     def _prune(heap: list, dead: dict, sign: int) -> None:
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
     def _rebalance(self) -> None:
         self._prune(self._low, self._dead_low, -1)
-        self._prune(self._high, self._dead_high, 1)
+        self._prune(self._high, self._dead_high, 2)
         if self._low_size > self._high_size + 1:
             heapq.heappush(self._high, -heapq.heappop(self._low))
             self._low_size -= 1
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             self._high_size -= 1
             self._low_size += 1
         self._prune(self._low, self._dead_low, -1)
-        self._prune(self._high, self._dead_high, 1)
+        self._prune(self._high, self._dead_high, 2)
 
     def add(self, x) -> None:
         self._check(x)
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def add(self, x) -> None:
         self._check(x)
         self._prune(self._low, self._dead_low, -1)
-        if not self._low or x <= -self._low[0]:
+        if not self._low or x < -self._low[0]:
             heapq.heappush(self._low, -x)
             self._low_size += 1
         else:
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
 
     def remove(self, x) -> None:
         self._check(x)
-        if self._low.count(-x) - self._dead_low.get(x, 0) > 0:
+        if self._low.count(-x) + self._dead_low.get(x, 0) > 0:
             self._dead_low[x] = self._dead_low.get(x, 0) + 1
             self._low_size -= 1
         elif self._high.count(x) - self._dead_high.get(x, 0) > 0:
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         if self._low.count(-x) - self._dead_low.get(x, 0) > 0:
             self._dead_low[x] = self._dead_low.get(x, 0) + 1
             self._low_size -= 1
-        elif self._high.count(x) - self._dead_high.get(x, 0) > 0:
+        elif self._high.count(x) + self._dead_high.get(x, 0) > 0:
             self._dead_high[x] = self._dead_high.get(x, 0) + 1
             self._high_size -= 1
         else:
```

## mutant 92
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
     @property
     def median(self):
         if self.count == 0:
-            raise ValueError("empty stream")
+            raise ValueError("XXempty streamXX")
         self._prune(self._low, self._dead_low, -1)
         self._prune(self._high, self._dead_high, 1)
         if self._low_size > self._high_size:
```

## mutant 95
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
         if self.count == 0:
             raise ValueError("empty stream")
         self._prune(self._low, self._dead_low, -1)
-        self._prune(self._high, self._dead_high, 1)
+        self._prune(self._high, self._dead_high, 2)
         if self._low_size > self._high_size:
             return -self._low[0]
         return (-self._low[0] + self._high[0]) / 2
```
