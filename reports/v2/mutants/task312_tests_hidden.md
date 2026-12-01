# task312 / tests_hidden: 3 surviving mutants

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
 def format_table(rows: list, headers=None, max_width=None) -> str:
     if max_width is not None and (isinstance(max_width, bool) or not isinstance(max_width, int) or max_width < 2):
-        raise ValueError("max_width must be an int >= 2")
+        raise ValueError("XXmax_width must be an int >= 2XX")
     if not rows and headers is None:
         return ""
     if headers is None and not isinstance(rows[0], list):
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     if not rows and headers is None:
         return ""
     if headers is None and not isinstance(rows[0], list):
-        raise ValueError("rows must be lists of equal length")
+        raise ValueError("XXrows must be lists of equal lengthXX")
     ncols = len(headers) if headers is not None else len(rows[0])
     for row in rows:
         if not isinstance(row, list) or len(row) != ncols:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     ncols = len(headers) if headers is not None else len(rows[0])
     for row in rows:
         if not isinstance(row, list) or len(row) != ncols:
-            raise ValueError("rows must be lists of equal length")
+            raise ValueError("XXrows must be lists of equal lengthXX")
     rendered = [[_render(cell, max_width) for cell in row] for row in rows]
     header_cells = [_render(h, max_width) for h in headers] if headers is not None else None
     widths = [0] * ncols
```
