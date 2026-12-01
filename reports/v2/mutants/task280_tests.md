# task280 / tests: 6 surviving mutants

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
           aggfunc: str = "sum", fill=None) -> dict[str, dict[str, Any]]:
     """Group rows by index and columns fields and aggregate the values field."""
     if aggfunc not in _FUNCS:
-        raise ValueError(f"unknown aggfunc {aggfunc!r}")
+        raise ValueError(f"XXunknown aggfunc {aggfunc!r}XX")
     cells: dict[tuple, list] = {}
     row_keys: set = set()
     col_keys: set = set()
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     col_keys: set = set()
     for record in rows:
         if index not in record or columns not in record:
-            continue
+            break
         key = (record[index], record[columns])
         row_keys.add(key[0])
         col_keys.add(key[1])
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         col_keys.add(key[1])
         cell = cells.setdefault(key, [])
         if aggfunc == "count":
-            cell.append(1)
+            cell.append(2)
         elif values in record:
             value = record[values]
             if isinstance(value, bool) or not isinstance(value, (int, float)):
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         elif values in record:
             value = record[values]
             if isinstance(value, bool) or not isinstance(value, (int, float)):
-                raise TypeError("values must be int or float for numeric aggfunc")
+                raise TypeError("XXvalues must be int or float for numeric aggfuncXX")
             cell.append(value)
     result: dict = {}
     for r in sorted(row_keys):
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 def to_table(pivoted: dict[str, dict[str, Any]]) -> list[list]:
     """Render a pivot result as a header row plus one row per index key."""
     cols: list = sorted({c for inner in pivoted.values() for c in inner})
-    table: list[list] = [["index", *cols]]
+    table: list[list] = [["index", /cols]]
     for r, inner in pivoted.items():
         table.append([r, *[inner.get(c) for c in cols]])
     return table
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,6 +51,6 @@
     cols: list = sorted({c for inner in pivoted.values() for c in inner})
     table: list[list] = [["index", *cols]]
     for r, inner in pivoted.items():
-        table.append([r, *[inner.get(c) for c in cols]])
+        table.append([r, /[inner.get(c) for c in cols]])
     return table
```
