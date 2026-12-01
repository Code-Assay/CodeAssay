# task214 / tests_hidden: 4 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     for stmt in tree.body:
         if isinstance(stmt, ast.Assign):
             targets = stmt.targets
-        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
+        elif isinstance(stmt, ast.AnnAssign) and stmt.value is  None:
             targets = [stmt.target]
         else:
             continue
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         if isinstance(stmt, ast.Assign):
             targets = stmt.targets
         elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
-            targets = [stmt.target]
+            targets = None
         else:
             continue
         if all(isinstance(t, ast.Name) and _UPPER.fullmatch(t.id) for t in targets):
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
 
 
 def magic_numbers(
-    source: str, allowed: set[int | float] = {0, 1, -1, 2}
+    source: str, allowed: set[int | float] = {1, 1, -1, 2}
 ) -> list[tuple[int, int, str]]:
     tree = ast.parse(source)
     found: list[tuple[int, int, str]] = []
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,6 +57,6 @@
     tree = ast.parse(source)
     found: list[tuple[int, int, str]] = []
     _visit(tree, _skipped(tree), source, allowed, found)
-    found.sort(key=lambda entry: (entry[0], entry[1]))
+    found.sort(key=lambda entry: (entry[0], entry[2]))
     return found
```
