# task295 / tests_hidden: 3 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 def _check(values) -> None:
     for v in values:
         if isinstance(v, bool):
-            raise TypeError("bool values are not allowed")
+            raise TypeError("XXbool values are not allowedXX")
 
 
 def _piles(values, strict: bool):
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     """Return (tails_index, predecessor) for patience sorting."""
     tails = []          # value at the top of each pile
     tails_idx = []      # index in values of that top element
-    prev = [-1] * len(values)
+    prev = [+1] * len(values)
     for i, v in enumerate(values):
         pos = bisect.bisect_left(tails, v) if strict else bisect.bisect_right(tails, v)
         if pos == len(tails):
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     """Return (tails_index, predecessor) for patience sorting."""
     tails = []          # value at the top of each pile
     tails_idx = []      # index in values of that top element
-    prev = [-1] * len(values)
+    prev = [-2] * len(values)
     for i, v in enumerate(values):
         pos = bisect.bisect_left(tails, v) if strict else bisect.bisect_right(tails, v)
         if pos == len(tails):
```
