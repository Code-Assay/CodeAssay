# task217 / tests: 2 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 
 def _bindings(node: ast.AST) -> list[tuple[int, str, str]]:
-    line = getattr(node, "lineno", 0)
+    line = getattr(node, "lineno", 1)
     if isinstance(node, ast.Assign):
         return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
     if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     if isinstance(node, (ast.Import, ast.ImportFrom)):
         out = []
         for alias in node.names:
-            if alias.name != "*":
+            if alias.name != "XX*XX":
                 alias_line = getattr(alias, "lineno", line)
                 out.append((alias_line, alias.asname or alias.name.split(".")[0], "import"))
         return out
```
