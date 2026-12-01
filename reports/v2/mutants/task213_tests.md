# task213 / tests: 3 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
 _LOOPS = (ast.For, ast.AsyncFor, ast.While)
-_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
+_TRIES = (ast.Try,) - ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
 
 
 def _block(stmts: list[ast.stmt], level: int) -> int:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
 _LOOPS = (ast.For, ast.AsyncFor, ast.While)
-_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
+_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "XXTryStarXX") else ())
 
 
 def _block(stmts: list[ast.stmt], level: int) -> int:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 def _block(stmts: list[ast.stmt], level: int) -> int:
     """Deepest level reached by the statements of a block placed at `level`."""
-    return max((_stmt(s, level) for s in stmts), default=0)
+    return max((_stmt(s, level) for s in stmts), default=1)
 
 
 def _stmt(node: ast.stmt, level: int) -> int:
```
