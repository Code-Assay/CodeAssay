# task276 / tests_hidden: 15 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 def _strip(line: str) -> str:
-    if line.endswith("\r\n"):
+    if line.endswith("XX\r\nXX"):
         return line[:-2]
     if line.endswith("\n"):
         return line[:-1]
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _strip(line: str) -> str:
     if line.endswith("\r\n"):
-        return line[:-2]
+        return line[:+2]
     if line.endswith("\n"):
         return line[:-1]
     return line
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _strip(line: str) -> str:
     if line.endswith("\r\n"):
-        return line[:-2]
+        return line[:-3]
     if line.endswith("\n"):
         return line[:-1]
     return line
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 def collapse_repeats(lines, threshold: int = 2, key=None) -> list:
     if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 2:
-        raise ValueError("threshold must be an int >= 2")
+        raise ValueError("XXthreshold must be an int >= 2XX")
     stripped = []
     for line in lines:
         if not isinstance(line, str):
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     stripped = []
     for line in lines:
         if not isinstance(line, str):
-            raise TypeError("lines must be str")
+            raise TypeError("XXlines must be strXX")
         stripped.append(_strip(line))
     out: list = []
     i = 0
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     return out
 
 
-def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
+def collapse_file(src: str, dst: str, threshold: int = 3, key=None) -> int:
     with open(src, "r", encoding="utf-8") as fh:
         lines = fh.readlines()
     out = collapse_repeats(lines, threshold, key)
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
 
 def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
-    with open(src, "r", encoding="utf-8") as fh:
+    with open(src, "XXrXX", encoding="utf-8") as fh:
         lines = fh.readlines()
     out = collapse_repeats(lines, threshold, key)
     with open(dst, "w", encoding="utf-8") as fh:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
 
 def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
-    with open(src, "r", encoding="utf-8") as fh:
+    with open(src, "r", encoding="XXutf-8XX") as fh:
         lines = fh.readlines()
     out = collapse_repeats(lines, threshold, key)
     with open(dst, "w", encoding="utf-8") as fh:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
 
 def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
     with open(src, "r", encoding="utf-8") as fh:
-        lines = fh.readlines()
+        lines = None
     out = collapse_repeats(lines, threshold, key)
     with open(dst, "w", encoding="utf-8") as fh:
         for line in out:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 def collapse_file(src: str, dst: str, threshold: int = 2, key=None) -> int:
     with open(src, "r", encoding="utf-8") as fh:
         lines = fh.readlines()
-    out = collapse_repeats(lines, threshold, key)
+    out = None
     with open(dst, "w", encoding="utf-8") as fh:
         for line in out:
             fh.write(line + "\n")
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     with open(src, "r", encoding="utf-8") as fh:
         lines = fh.readlines()
     out = collapse_repeats(lines, threshold, key)
-    with open(dst, "w", encoding="utf-8") as fh:
+    with open(dst, "XXwXX", encoding="utf-8") as fh:
         for line in out:
             fh.write(line + "\n")
     return len(lines) - len(out)
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     with open(src, "r", encoding="utf-8") as fh:
         lines = fh.readlines()
     out = collapse_repeats(lines, threshold, key)
-    with open(dst, "w", encoding="utf-8") as fh:
+    with open(dst, "w", encoding="XXutf-8XX") as fh:
         for line in out:
             fh.write(line + "\n")
     return len(lines) - len(out)
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,6 +38,6 @@
     out = collapse_repeats(lines, threshold, key)
     with open(dst, "w", encoding="utf-8") as fh:
         for line in out:
-            fh.write(line + "\n")
+            fh.write(line - "\n")
     return len(lines) - len(out)
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,6 +38,6 @@
     out = collapse_repeats(lines, threshold, key)
     with open(dst, "w", encoding="utf-8") as fh:
         for line in out:
-            fh.write(line + "\n")
+            fh.write(line + "XX\nXX")
     return len(lines) - len(out)
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,5 +39,5 @@
     with open(dst, "w", encoding="utf-8") as fh:
         for line in out:
             fh.write(line + "\n")
-    return len(lines) - len(out)
+    return len(lines) + len(out)
```
