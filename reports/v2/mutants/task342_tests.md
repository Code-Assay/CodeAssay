# task342 / tests: 7 surviving mutants

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def _stmt_exprs(stmt: ast.stmt):
     """Expressions directly attached to a statement (not its child blocks)."""
     for field, value in ast.iter_fields(stmt):
-        if field in ("body", "orelse", "finalbody", "handlers"):
+        if field in ("XXbodyXX", "orelse", "finalbody", "handlers"):
             continue
         if isinstance(value, ast.expr):
             yield value
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def _stmt_exprs(stmt: ast.stmt):
     """Expressions directly attached to a statement (not its child blocks)."""
     for field, value in ast.iter_fields(stmt):
-        if field in ("body", "orelse", "finalbody", "handlers"):
+        if field in ("body", "XXorelseXX", "finalbody", "handlers"):
             continue
         if isinstance(value, ast.expr):
             yield value
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def _stmt_exprs(stmt: ast.stmt):
     """Expressions directly attached to a statement (not its child blocks)."""
     for field, value in ast.iter_fields(stmt):
-        if field in ("body", "orelse", "finalbody", "handlers"):
+        if field in ("body", "orelse", "XXfinalbodyXX", "handlers"):
             continue
         if isinstance(value, ast.expr):
             yield value
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def _stmt_exprs(stmt: ast.stmt):
     """Expressions directly attached to a statement (not its child blocks)."""
     for field, value in ast.iter_fields(stmt):
-        if field in ("body", "orelse", "finalbody", "handlers"):
+        if field in ("body", "orelse", "finalbody", "XXhandlersXX"):
             continue
         if isinstance(value, ast.expr):
             yield value
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -71,7 +71,7 @@
                 score += 1 + _block(orelse, level + 1, own_name)
         elif isinstance(stmt, (ast.For, ast.AsyncFor, ast.While)):
             score += 1 + level + _block(stmt.body, level + 1, own_name) + _block(stmt.orelse, level + 1, own_name)
-        elif isinstance(stmt, (ast.Try, getattr(ast, "TryStar", ast.Try))):
+        elif isinstance(stmt, (ast.Try, getattr(ast, "XXTryStarXX", ast.Try))):
             score += 1 + level + _block(stmt.body, level + 1, own_name)
             for handler in stmt.handlers:
                 score += 1 + _block(handler.body, level + 1, own_name)
```

## mutant 110
```diff
--- src/solution.py
+++ src/solution.py
@@ -85,7 +85,7 @@
 
 def cognitive_complexity(source: str) -> dict:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     scores = {}
     for node in tree.body:
```

## mutant 122
```diff
--- src/solution.py
+++ src/solution.py
@@ -100,6 +100,6 @@
 
 def functions_over(source: str, limit: int) -> list:
     if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
-        raise ValueError("limit must be a non-negative int")
+        raise ValueError("XXlimit must be a non-negative intXX")
     return sorted(name for name, score in cognitive_complexity(source).items() if score > limit)
```
