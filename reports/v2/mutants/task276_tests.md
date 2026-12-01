# task276 / tests: 3 surviving mutants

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
