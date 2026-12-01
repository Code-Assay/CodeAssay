# task334 / tests_hidden: 2 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _parse(source: str) -> ast.Module:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     return ast.parse(source)
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     while stack:
         node = stack.pop()
         if isinstance(node, _SCOPES):
-            continue
+            break
         if isinstance(node, ast.Raise) and node.exc is not None and node.cause is None:
             lines.append(node.lineno)
         for child in ast.iter_child_nodes(node):
```
