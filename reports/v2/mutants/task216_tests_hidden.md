# task216 / tests_hidden: 4 surviving mutants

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

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if isinstance(stmt, (ast.With, ast.AsyncWith)):
         return [stmt.body]
     if isinstance(stmt, _TRIES):
-        blocks = [stmt.body, stmt.orelse, stmt.finalbody]
+        blocks = None
         blocks.extend(handler.body for handler in stmt.handlers)
         return blocks
     if isinstance(stmt, ast.Match):
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     for index, stmt in enumerate(stmts):
         if _terminates(stmt) and index + 1 < len(stmts):
             found.add(stmts[index + 1].lineno)
-            break
+            continue
     for stmt in stmts:
         for block in _child_blocks(stmt):
             _scan(block, found)
```
