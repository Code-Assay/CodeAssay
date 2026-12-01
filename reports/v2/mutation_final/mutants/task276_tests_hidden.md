# task276 / tests_hidden: 5 surviving mutants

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
