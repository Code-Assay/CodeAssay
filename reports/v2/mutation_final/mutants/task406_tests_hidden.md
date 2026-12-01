# task406 / tests_hidden: 12 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 def _find_group(pattern: str):
     """Return (start, end) of the first top-level brace group, or None."""
     depth = 0
-    start = None
+    start = ""
     for i, ch in enumerate(pattern):
         if ch == "{":
             if depth == 0:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
             depth += 1
         elif ch == "}":
             if depth == 0:
-                raise ValueError("unbalanced braces")
+                raise ValueError("XXunbalanced bracesXX")
             depth -= 1
             if depth == 0:
                 return start, i
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             if depth == 0:
                 return start, i
     if depth != 0:
-        raise ValueError("unbalanced braces")
+        raise ValueError("XXunbalanced bracesXX")
     return None
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     current = []
     for ch in body:
         if ch == "{":
-            depth += 1
+            depth = 1
         elif ch == "}":
             depth -= 1
         if ch == "," and depth == 0:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     current = []
     for ch in body:
         if ch == "{":
-            depth += 1
+            depth -= 1
         elif ch == "}":
             depth -= 1
         if ch == "," and depth == 0:
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     current = []
     for ch in body:
         if ch == "{":
-            depth += 1
+            depth += 2
         elif ch == "}":
             depth -= 1
         if ch == "," and depth == 0:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     for ch in body:
         if ch == "{":
             depth += 1
-        elif ch == "}":
+        elif ch == "XX}XX":
             depth -= 1
         if ch == "," and depth == 0:
             parts.append("".join(current))
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if ch == "{":
             depth += 1
         elif ch == "}":
-            depth -= 1
+            depth = 1
         if ch == "," and depth == 0:
             parts.append("".join(current))
             current = []
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if ch == "{":
             depth += 1
         elif ch == "}":
-            depth -= 1
+            depth += 1
         if ch == "," and depth == 0:
             parts.append("".join(current))
             current = []
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if ch == "{":
             depth += 1
         elif ch == "}":
-            depth -= 1
+            depth -= 2
         if ch == "," and depth == 0:
             parts.append("".join(current))
             current = []
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
 
 def expand_braces(pattern: str) -> list:
     if not isinstance(pattern, str):
-        raise TypeError("pattern must be a str")
+        raise TypeError("XXpattern must be a strXX")
     group = _find_group(pattern)
     if group is None:
         return [pattern]
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     match = _RANGE.fullmatch(body)
     if match:
         lo, hi = int(match.group(1)), int(match.group(2))
-        step = 1 if lo <= hi else -1
+        step = 1 if lo < hi else -1
         alternatives = [str(n) for n in range(lo, hi + step, step)]
     else:
         alternatives = _split_alternatives(body)
```
