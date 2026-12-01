# task214 / tests: 2 surviving mutants

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
             targets = [stmt.target]
         else:
-            continue
+            break
         if all(isinstance(t, ast.Name) and _UPPER.fullmatch(t.id) for t in targets):
             skip.add(id(stmt.value))
     for node in ast.walk(tree):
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
