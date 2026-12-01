# task333 / tests: 2 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 
 def _parse(source: str) -> ast.Module:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     return ast.parse(source)
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
                         visit([child], prefix)
-                    elif isinstance(getattr(child, "body", None), list):
+                    elif isinstance(getattr(child, "XXbodyXX", None), list):
                         visit(child.body, prefix)
 
     visit(tree.body, "")
```
