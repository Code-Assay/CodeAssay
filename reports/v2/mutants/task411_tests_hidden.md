# task411 / tests_hidden: 7 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def contingency(rows: list) -> dict:
     if not isinstance(rows, list):
-        raise TypeError("rows must be a list of pairs")
+        raise TypeError("XXrows must be a list of pairsXX")
     for pair in rows:
         if (not isinstance(pair, tuple) or len(pair) != 2
                 or not all(isinstance(x, str) for x in pair)):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     for pair in rows:
         if (not isinstance(pair, tuple) or len(pair) != 2
                 or not all(isinstance(x, str) for x in pair)):
-            raise TypeError("each row must be a (row_category, column_category) pair of str")
+            raise TypeError("XXeach row must be a (row_category, column_category) pair of strXX")
     if not rows:
         raise ValueError("rows must not be empty")
     row_cats = sorted({r for r, _ in rows})
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
                 or not all(isinstance(x, str) for x in pair)):
             raise TypeError("each row must be a (row_category, column_category) pair of str")
     if not rows:
-        raise ValueError("rows must not be empty")
+        raise ValueError("XXrows must not be emptyXX")
     row_cats = sorted({r for r, _ in rows})
     col_cats = sorted({c for _, c in rows})
     table = {r: {c: 0 for c in col_cats} for r in row_cats}
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def chi_square(table: dict) -> tuple:
     row_cats, col_cats, counts = table["rows"], table["cols"], table["table"]
     if len(row_cats) < 2 or len(col_cats) < 2:
-        raise ValueError("chi-square needs at least two rows and two columns")
+        raise ValueError("XXchi-square needs at least two rows and two columnsXX")
     row_totals = {r: sum(counts[r][c] for c in col_cats) for r in row_cats}
     col_totals = {c: sum(counts[r][c] for r in row_cats) for c in col_cats}
     total = sum(row_totals.values())
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     row_totals = {r: sum(counts[r][c] for c in col_cats) for r in row_cats}
     col_totals = {c: sum(counts[r][c] for r in row_cats) for c in col_cats}
     total = sum(row_totals.values())
-    if any(v <= 0 for v in row_totals.values()) or any(v <= 0 for v in col_totals.values()):
+    if any(v <= 1 for v in row_totals.values()) or any(v <= 0 for v in col_totals.values()):
         raise ValueError("every expected count must be positive")
     statistic = 0.0
     for r in row_cats:
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     row_totals = {r: sum(counts[r][c] for c in col_cats) for r in row_cats}
     col_totals = {c: sum(counts[r][c] for r in row_cats) for c in col_cats}
     total = sum(row_totals.values())
-    if any(v <= 0 for v in row_totals.values()) or any(v <= 0 for v in col_totals.values()):
+    if any(v <= 0 for v in row_totals.values()) or any(v <= 1 for v in col_totals.values()):
         raise ValueError("every expected count must be positive")
     statistic = 0.0
     for r in row_cats:
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     col_totals = {c: sum(counts[r][c] for r in row_cats) for c in col_cats}
     total = sum(row_totals.values())
     if any(v <= 0 for v in row_totals.values()) or any(v <= 0 for v in col_totals.values()):
-        raise ValueError("every expected count must be positive")
+        raise ValueError("XXevery expected count must be positiveXX")
     statistic = 0.0
     for r in row_cats:
         for c in col_cats:
```
