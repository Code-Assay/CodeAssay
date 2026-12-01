# task336 / tests: 2 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 _SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
 _LOOPS = (ast.For, ast.AsyncFor, ast.While)
-_TRIES = (ast.Try, getattr(ast, "TryStar", ast.Try))
+_TRIES = (ast.Try, getattr(ast, "XXTryStarXX", ast.Try))
 
 
 def _is_string_value(node: ast.expr, strings: set) -> bool:
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -97,7 +97,7 @@
 
 def string_concat_in_loops(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     found: list = []
     _walk(tree.body, set(), False, found)
```
