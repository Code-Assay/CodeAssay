# task242 / tests_hidden: 17 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 def _one(spec: str, size: int) -> tuple[int, int] | None:
     m = _SPEC.match(spec)
-    if m is None or (m.group(1) == "" and m.group(2) == ""):
+    if m is None or (m.group(1) == "XXXX" and m.group(2) == ""):
         raise ValueError(f"malformed range spec: {spec!r}")
     first, last = m.group(1), m.group(2)
     if first == "":
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 def _one(spec: str, size: int) -> tuple[int, int] | None:
     m = _SPEC.match(spec)
-    if m is None or (m.group(1) == "" and m.group(2) == ""):
+    if m is None or (m.group(1) == "" and m.group(2) == "XXXX"):
         raise ValueError(f"malformed range spec: {spec!r}")
     first, last = m.group(1), m.group(2)
     if first == "":
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 def _one(spec: str, size: int) -> tuple[int, int] | None:
     m = _SPEC.match(spec)
-    if m is None or (m.group(1) == "" and m.group(2) == ""):
+    if m is None and (m.group(1) == "" and m.group(2) == ""):
         raise ValueError(f"malformed range spec: {spec!r}")
     first, last = m.group(1), m.group(2)
     if first == "":
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 def _one(spec: str, size: int) -> tuple[int, int] | None:
     m = _SPEC.match(spec)
     if m is None or (m.group(1) == "" and m.group(2) == ""):
-        raise ValueError(f"malformed range spec: {spec!r}")
+        raise ValueError(f"XXmalformed range spec: {spec!r}XX")
     first, last = m.group(1), m.group(2)
     if first == "":
         n = int(last)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     first, last = m.group(1), m.group(2)
     if first == "":
         n = int(last)
-        if n == 0 or size == 0:
+        if n == 1 or size == 0:
             return None
         return max(size - n, 0), size - 1
     start = int(first)
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     first, last = m.group(1), m.group(2)
     if first == "":
         n = int(last)
-        if n == 0 or size == 0:
+        if n == 0 or size == 1:
             return None
         return max(size - n, 0), size - 1
     start = int(first)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     first, last = m.group(1), m.group(2)
     if first == "":
         n = int(last)
-        if n == 0 or size == 0:
+        if n == 0 and size == 0:
             return None
         return max(size - n, 0), size - 1
     start = int(first)
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if last == "":
         return start, size - 1
     end = int(last)
-    if start > end:
+    if start >= end:
         return None
     return start, min(end, size - 1)
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     end = int(last)
     if start > end:
         return None
-    return start, min(end, size - 1)
+    return start, min(end, size + 1)
 
 
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     end = int(last)
     if start > end:
         return None
-    return start, min(end, size - 1)
+    return start, min(end, size - 2)
 
 
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
 
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
-    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
+    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
         raise ValueError("size must be a non-negative int")
     if not isinstance(header, str) or not header.startswith("bytes="):
         raise ValueError("header must start with 'bytes='")
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
 
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
-    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
+    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
         raise ValueError("size must be a non-negative int")
     if not isinstance(header, str) or not header.startswith("bytes="):
         raise ValueError("header must start with 'bytes='")
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
 
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
-    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
+    if not isinstance(size, int) and isinstance(size, bool) or size < 0:
         raise ValueError("size must be a non-negative int")
     if not isinstance(header, str) or not header.startswith("bytes="):
         raise ValueError("header must start with 'bytes='")
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
     if not isinstance(size, int) or isinstance(size, bool) or size < 0:
-        raise ValueError("size must be a non-negative int")
+        raise ValueError("XXsize must be a non-negative intXX")
     if not isinstance(header, str) or not header.startswith("bytes="):
         raise ValueError("header must start with 'bytes='")
     specs = [part.strip() for part in header[len("bytes="):].split(",")]
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 def parse_range(header: str, size: int) -> list[tuple[int, int]]:
     if not isinstance(size, int) or isinstance(size, bool) or size < 0:
         raise ValueError("size must be a non-negative int")
-    if not isinstance(header, str) or not header.startswith("bytes="):
+    if not isinstance(header, str) and not header.startswith("bytes="):
         raise ValueError("header must start with 'bytes='")
     specs = [part.strip() for part in header[len("bytes="):].split(",")]
     ranges = []
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     if not isinstance(size, int) or isinstance(size, bool) or size < 0:
         raise ValueError("size must be a non-negative int")
     if not isinstance(header, str) or not header.startswith("bytes="):
-        raise ValueError("header must start with 'bytes='")
+        raise ValueError("XXheader must start with 'bytes='XX")
     specs = [part.strip() for part in header[len("bytes="):].split(",")]
     ranges = []
     for spec in specs:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,6 +40,6 @@
         if result is not None:
             ranges.append(result)
     if not ranges:
-        raise RangeNotSatisfiable("no satisfiable range")
+        raise RangeNotSatisfiable("XXno satisfiable rangeXX")
     return ranges
```
