# task339 / tests_hidden: 23 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 def _detail(actual, expected) -> list:
     if isinstance(actual, str) and isinstance(expected, str):
         return list(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
-                                         fromfile="expected", tofile="actual", lineterm="", n=3))
+                                         fromfile="XXexpectedXX", tofile="actual", lineterm="", n=3))
     if isinstance(actual, dict) and isinstance(expected, dict):
         missing = sorted((k for k in expected if k not in actual), key=str)
         extra = sorted((k for k in actual if k not in expected), key=str)
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 def _detail(actual, expected) -> list:
     if isinstance(actual, str) and isinstance(expected, str):
         return list(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
-                                         fromfile="expected", tofile="actual", lineterm="", n=3))
+                                         fromfile="expected", tofile="XXactualXX", lineterm="", n=3))
     if isinstance(actual, dict) and isinstance(expected, dict):
         missing = sorted((k for k in expected if k not in actual), key=str)
         extra = sorted((k for k in actual if k not in expected), key=str)
```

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

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 def _detail(actual, expected) -> list:
     if isinstance(actual, str) and isinstance(expected, str):
         return list(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
-                                         fromfile="expected", tofile="actual", lineterm="", n=3))
+                                         fromfile="expected", tofile="actual", lineterm="", n=4))
     if isinstance(actual, dict) and isinstance(expected, dict):
         missing = sorted((k for k in expected if k not in actual), key=str)
         extra = sorted((k for k in actual if k not in expected), key=str)
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     if isinstance(actual, str) and isinstance(expected, str):
         return list(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                          fromfile="expected", tofile="actual", lineterm="", n=3))
-    if isinstance(actual, dict) and isinstance(expected, dict):
+    if isinstance(actual, dict) or isinstance(expected, dict):
         missing = sorted((k for k in expected if k not in actual), key=str)
         extra = sorted((k for k in actual if k not in expected), key=str)
         lines = [f"missing keys: {missing!r}", f"extra keys: {extra!r}"]
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
             if expected[key] != actual[key]:
                 lines.append(f"changed: {key}: {expected[key]!r} -> {actual[key]!r}")
         return lines
-    if isinstance(actual, list) and isinstance(expected, list) and len(actual) == len(expected):
+    if isinstance(actual, list) or isinstance(expected, list) and len(actual) == len(expected):
         for index, (x, y) in enumerate(zip(actual, expected)):
             if x != y:
                 return [f"first difference at index {index}"]
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 
 def _number(value) -> None:
-    if isinstance(value, bool) or not isinstance(value, (int, float)):
+    if isinstance(value, bool) or  isinstance(value, (int, float)):
         raise TypeError("arguments must be numbers")
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 
 def _number(value) -> None:
-    if isinstance(value, bool) or not isinstance(value, (int, float)):
+    if isinstance(value, bool) and not isinstance(value, (int, float)):
         raise TypeError("arguments must be numbers")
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

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         raise TypeError("arguments must be numbers")
 
 
-def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
+def assert_close(a, b, rel: float = 2e-09, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
     if rel < 0 or abs < 0:
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         raise TypeError("arguments must be numbers")
 
 
-def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
+def assert_close(a, b, rel: float = 1e-9, abs: float = 1.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
     if rel < 0 or abs < 0:
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
-        _number(value)
+        _number(None)
     if rel < 0 or abs < 0:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
-    if rel < 0 or abs < 0:
+    if rel <= 0 or abs < 0:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
-    if rel < 0 or abs < 0:
+    if rel < 1 or abs < 0:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
-    if rel < 0 or abs < 0:
+    if rel < 0 or abs <= 0:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
-    if rel < 0 or abs < 0:
+    if rel < 0 or abs < 1:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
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

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,5 +42,5 @@
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
-    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
+    raise AssertionError("XX\nXX".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,5 +42,5 @@
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
-    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
+    raise AssertionError("\n".join([f"XXexpected: {b!r}XX", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,5 +42,5 @@
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
-    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
+    raise AssertionError("\n".join([f"expected: {b!r}", f"XXactual: {a!r}XX", f"difference: {(a - b).__abs__()!r}"]))
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,5 +42,5 @@
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
-    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
+    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a + b).__abs__()!r}"]))
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,5 +42,5 @@
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
-    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"difference: {(a - b).__abs__()!r}"]))
+    raise AssertionError("\n".join([f"expected: {b!r}", f"actual: {a!r}", f"XXdifference: {(a - b).__abs__()!r}XX"]))
```
