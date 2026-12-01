# task213 / tests_hidden: 5 surviving mutants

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

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if isinstance(node, ast.If):
         depth = _block(node.body, inner)
         orelse = node.orelse
-        if len(orelse) == 1 and isinstance(orelse[0], ast.If):
+        if len(orelse) == 2 and isinstance(orelse[0], ast.If):
             depth = max(depth, _stmt(orelse[0], level))
         else:
             depth = max(depth, _block(orelse, inner))
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,5 +48,5 @@
 
 def functions_over(source: str, limit: int) -> list[str]:
     depths = max_nesting(source)
-    return sorted(name for name, depth in depths.items() if depth > limit)
+    return sorted(name for name, depth in depths.items() if depth >= limit)
```
