# task407 / tests_hidden: 18 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 from fractions import Fraction
 
-_BINARY = ["KiB", "MiB", "GiB", "TiB"]
+_BINARY = None
 _DECIMAL = ["kB", "MB", "GB", "TB"]
 _UNITS = {u.lower(): 1024 ** (i + 1) for i, u in enumerate(_BINARY)}
 _UNITS.update({u.lower(): 1000 ** (i + 1) for i, u in enumerate(_DECIMAL)})
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from fractions import Fraction
 
 _BINARY = ["KiB", "MiB", "GiB", "TiB"]
-_DECIMAL = ["kB", "MB", "GB", "TB"]
+_DECIMAL = None
 _UNITS = {u.lower(): 1024 ** (i + 1) for i, u in enumerate(_BINARY)}
 _UNITS.update({u.lower(): 1000 ** (i + 1) for i, u in enumerate(_DECIMAL)})
 _UNITS["b"] = 1
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _BINARY = ["KiB", "MiB", "GiB", "TiB"]
 _DECIMAL = ["kB", "MB", "GB", "TB"]
-_UNITS = {u.lower(): 1024 ** (i + 1) for i, u in enumerate(_BINARY)}
+_UNITS = None
 _UNITS.update({u.lower(): 1000 ** (i + 1) for i, u in enumerate(_DECIMAL)})
 _UNITS["b"] = 1
 _UNITS[""] = 1
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def format_size(n: int, binary: bool = True) -> str:
-    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
+    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
         raise ValueError("n must be a non-negative int")
     base = 1024 if binary else 1000
     units = _BINARY if binary else _DECIMAL
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def format_size(n: int, binary: bool = True) -> str:
-    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
+    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
         raise ValueError("n must be a non-negative int")
     base = 1024 if binary else 1000
     units = _BINARY if binary else _DECIMAL
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def format_size(n: int, binary: bool = True) -> str:
-    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
+    if isinstance(n, bool) and not isinstance(n, int) or n < 0:
         raise ValueError("n must be a non-negative int")
     base = 1024 if binary else 1000
     units = _BINARY if binary else _DECIMAL
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def format_size(n: int, binary: bool = True) -> str:
     if isinstance(n, bool) or not isinstance(n, int) or n < 0:
-        raise ValueError("n must be a non-negative int")
+        raise ValueError("XXn must be a non-negative intXX")
     base = 1024 if binary else 1000
     units = _BINARY if binary else _DECIMAL
     if n < base:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         raise ValueError("n must be a non-negative int")
     base = 1024 if binary else 1000
     units = _BINARY if binary else _DECIMAL
-    if n < base:
+    if n <= base:
         return f"{n} B"
     value = Fraction(n)
     unit = None
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     base = 1024 if binary else 1000
     units = _BINARY if binary else _DECIMAL
     if n < base:
-        return f"{n} B"
+        return f"XX{n} BXX"
     value = Fraction(n)
     unit = None
     for candidate in units:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     if n < base:
         return f"{n} B"
     value = Fraction(n)
-    unit = None
+    unit = ""
     for candidate in units:
         value /= base
         unit = candidate
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     try:
         return f"{float(value):.1f} {unit}"
     except OverflowError:
-        raise ValueError("n is too large to render") from None
+        raise ValueError("XXn is too large to renderXX") from None
 
 
 def parse_size(text: str) -> int:
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
 def parse_size(text: str) -> int:
     if not isinstance(text, str):
-        raise ValueError("text must be a str")
+        raise ValueError("XXtext must be a strXX")
     match = _SIZE.match(text)
     if not match:
         raise ValueError(f"cannot parse size {text!r}")
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         raise ValueError("text must be a str")
     match = _SIZE.match(text)
     if not match:
-        raise ValueError(f"cannot parse size {text!r}")
+        raise ValueError(f"XXcannot parse size {text!r}XX")
     number, unit = match.group(1), match.group(2).lower()
     if unit not in _UNITS:
         raise ValueError(f"unknown unit {match.group(2)!r}")
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         raise ValueError(f"cannot parse size {text!r}")
     number, unit = match.group(1), match.group(2).lower()
     if unit not in _UNITS:
-        raise ValueError(f"unknown unit {match.group(2)!r}")
+        raise ValueError(f"XXunknown unit {match.group(2)!r}XX")
     return round(Fraction(number) * _UNITS[unit])
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
 def usage_report(root: str, depth: int = 1) -> list:
     if not os.path.isdir(root):
         raise FileNotFoundError(root)
-    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
+    if isinstance(depth, bool) and not isinstance(depth, int) or depth < 0:
         raise ValueError("depth must be a non-negative int")
     totals = {}
     for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     if not os.path.isdir(root):
         raise FileNotFoundError(root)
     if isinstance(depth, bool) or not isinstance(depth, int) or depth < 0:
-        raise ValueError("depth must be a non-negative int")
+        raise ValueError("XXdepth must be a non-negative intXX")
     totals = {}
     for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
         rel = os.path.relpath(dirpath, root).replace(os.sep, "/")
```

## mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         parts = [] if rel == "." else rel.split("/")
         for k in range(len(parts) + 1):
             key = "/".join(parts[:k]) or "."
-            totals[key] = totals.get(key, 0) + size
+            totals[key] = totals.get(key, 1) + size
     rows = [(path, total) for path, total in totals.items()
             if path == "." or path.count("/") + 1 <= depth]
     return sorted(rows, key=lambda r: (-r[1], r[0]))
```

## mutant 103
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,5 +63,5 @@
             totals[key] = totals.get(key, 0) + size
     rows = [(path, total) for path, total in totals.items()
             if path == "." or path.count("/") + 1 <= depth]
-    return sorted(rows, key=lambda r: (-r[1], r[0]))
+    return sorted(rows, key=lambda r: (-r[1], r[1]))
```
