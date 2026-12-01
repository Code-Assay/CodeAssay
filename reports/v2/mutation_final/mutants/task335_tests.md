# task335 / tests: 3 surviving mutants

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
             names.add(node.name)
         elif isinstance(node, (ast.Import, ast.ImportFrom)):
             for alias in node.names:
-                names.add((alias.asname or alias.name).split(".")[0])
+                names.add((alias.asname or alias.name).split("XX.XX")[0])
     return names
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
             bound.add(node.id)
         elif isinstance(node, (ast.Import, ast.ImportFrom)):
-            bound.update((a.asname or a.name).split(".")[0] for a in node.names)
+            bound.update((a.asname or a.name).split("XX.XX")[0] for a in node.names)
         elif isinstance(node, ast.ExceptHandler) and node.name:
             bound.add(node.name)
         stack.extend(ast.iter_child_nodes(node))
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -96,7 +96,7 @@
 
 def global_usage(source: str) -> dict:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     module_names = _module_names(tree)
     declarations, writes, reads = [], set(), set()
```
