# task289 / tests_hidden: 4 surviving mutants

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def join(left: list, right: list, on: str, how: str = "inner", suffixes: tuple = ("_l", "_r")) -> list:
     if how not in HOWS:
-        raise ValueError(f"unknown how: {how!r}")
+        raise ValueError(f"XXunknown how: {how!r}XX")
     if suffixes[0] == suffixes[1]:
         raise ValueError("suffixes must differ")
     for row in list(left) + list(right):
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     if how not in HOWS:
         raise ValueError(f"unknown how: {how!r}")
     if suffixes[0] == suffixes[1]:
-        raise ValueError("suffixes must differ")
+        raise ValueError("XXsuffixes must differXX")
     for row in list(left) + list(right):
         if not isinstance(row, dict):
             raise TypeError("rows must be dicts")
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("suffixes must differ")
     for row in list(left) + list(right):
         if not isinstance(row, dict):
-            raise TypeError("rows must be dicts")
+            raise TypeError("XXrows must be dictsXX")
     lf, rf = _fields(left, on), _fields(right, on)
     shared = set(lf) & set(rf)
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
             for idx in matches:
                 matched_right.add(idx)
                 output.append(merged(lrow, right[idx]))
-        elif how in ("left", "outer"):
+        elif how in ("XXleftXX", "outer"):
             output.append(merged(lrow, None))
     if how in ("right", "outer"):
         for idx, rrow in enumerate(right):
```
