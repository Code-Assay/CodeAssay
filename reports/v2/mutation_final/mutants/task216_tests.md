# task216 / tests: 2 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 import ast
 
 _TERMINAL = (ast.Return, ast.Raise, ast.Break, ast.Continue)
-_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
+_TRIES = (ast.Try,) - ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
 
 
 def _block_terminates(stmts: list[ast.stmt]) -> bool:
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 import ast
 
 _TERMINAL = (ast.Return, ast.Raise, ast.Break, ast.Continue)
-_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())
+_TRIES = (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "XXTryStarXX") else ())
 
 
 def _block_terminates(stmts: list[ast.stmt]) -> bool:
```
