# task332 / tests: 2 surviving mutants

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 
 def docstring_arg_issues(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     issues: list = []
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
                         visit([child], prefix, in_class)
-                    elif isinstance(getattr(child, "body", None), list):
+                    elif isinstance(getattr(child, "XXbodyXX", None), list):
                         visit(child.body, prefix, in_class)
 
     visit(tree.body, "", False)
```
