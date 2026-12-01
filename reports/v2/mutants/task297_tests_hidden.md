# task297 / tests_hidden: 9 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 def _check(start, end) -> None:
     for v in (start, end):
         if isinstance(v, bool) or not isinstance(v, (int, float)):
-            raise TypeError("interval bounds must be numbers")
+            raise TypeError("XXinterval bounds must be numbersXX")
         if isinstance(v, float) and not math.isfinite(v):
             raise ValueError("interval bounds must be finite")
     if start > end:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         if isinstance(v, bool) or not isinstance(v, (int, float)):
             raise TypeError("interval bounds must be numbers")
         if isinstance(v, float) and not math.isfinite(v):
-            raise ValueError("interval bounds must be finite")
+            raise ValueError("XXinterval bounds must be finiteXX")
     if start > end:
         raise ValueError("start must not exceed end")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if isinstance(v, float) and not math.isfinite(v):
             raise ValueError("interval bounds must be finite")
     if start > end:
-        raise ValueError("start must not exceed end")
+        raise ValueError("XXstart must not exceed endXX")
 
 
 def _pair(item) -> tuple:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 def _pair(item) -> tuple:
     if not isinstance(item, (tuple, list)) or len(item) != 2:
-        raise TypeError("each interval must be a (start, end) pair")
+        raise TypeError("XXeach interval must be a (start, end) pairXX")
     return item[0], item[1]
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         _check(start, end)
         self._intervals.append((start, end))
         self._rebuild()
-        return len(self._intervals) - 1
+        return len(self._intervals) + 1
 
     def _candidates(self, hi):
         """Indices (in sorted order) of intervals with start <= hi, scanned from
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         _check(start, end)
         self._intervals.append((start, end))
         self._rebuild()
-        return len(self._intervals) - 1
+        return len(self._intervals) - 2
 
     def _candidates(self, hi):
         """Indices (in sorted order) of intervals with start <= hi, scanned from
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
 
     def overlapping(self, lo, hi) -> list:
         if lo > hi:
-            raise ValueError("lo must not exceed hi")
+            raise ValueError("XXlo must not exceed hiXX")
         found = []
         pos = self._candidates(hi) - 1
         while pos >= 0 and self._prefix_max[pos] >= lo:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         current_start = current_end = None
         for pos in range(len(self._order)):
             start, end = self._intervals[self._order[pos]]
-            if current_end is None or start > current_end:
+            if current_end is None or start >= current_end:
                 if current_end is not None:
                     total += current_end - current_start
                 current_start, current_end = start, end
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
             start, end = self._intervals[self._order[pos]]
             if current_end is None or start > current_end:
                 if current_end is not None:
-                    total += current_end - current_start
+                    total = current_end - current_start
                 current_start, current_end = start, end
             else:
                 current_end = max(current_end, end)
```
