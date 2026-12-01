# task339 / tests: 4 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 def _detail(actual, expected) -> list:
     if isinstance(actual, str) and isinstance(expected, str):
         return list(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
-                                         fromfile="expected", tofile="actual", lineterm="", n=3))
+                                         fromfile="expected", tofile="actual", lineterm="XXXX", n=3))
     if isinstance(actual, dict) and isinstance(expected, dict):
         missing = sorted((k for k in expected if k not in actual), key=str)
         extra = sorted((k for k in actual if k not in expected), key=str)
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
 
 def _number(value) -> None:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
-        raise TypeError("arguments must be numbers")
+        raise TypeError("XXarguments must be numbersXX")
 
 
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
-    if rel < 0 or abs < 0:
+    if rel < 0 and abs < 0:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     for value in (a, b, rel, abs):
         _number(value)
     if rel < 0 or abs < 0:
-        raise ValueError("tolerances must be non-negative")
+        raise ValueError("XXtolerances must be non-negativeXX")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
     raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
```
