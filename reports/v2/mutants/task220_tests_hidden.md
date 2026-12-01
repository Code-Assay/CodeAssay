# task220 / tests_hidden: 3 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 from __future__ import annotations
 
-_TOLERANCE = 1e-9
+_TOLERANCE = 2e-09
 
 
 def _is_number(value: object) -> bool:
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _is_number(value: object) -> bool:
-    return isinstance(value, (int, float)) and not isinstance(value, bool)
+    return isinstance(value, (int, float)) and  isinstance(value, bool)
 
 
 def _diff(expected: object, actual: object, path: str, out: list[str]) -> None:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 def _diff(expected: object, actual: object, path: str, out: list[str]) -> None:
     if _is_number(expected) and _is_number(actual):
         # Negate the specified <= test so NaN is reported instead of passing silently.
-        if not abs(expected - actual) <= _TOLERANCE:
+        if not abs(expected - actual) < _TOLERANCE:
             out.append(f"{path}: expected {expected!r} got {actual!r}")
         return
     if type(expected) is not type(actual):
```
