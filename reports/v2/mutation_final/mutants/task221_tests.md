# task221 / tests: 4 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 import ast
 
-_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
+_FUNCS = None
 _SCOPES = _FUNCS + (ast.ClassDef,)
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 import ast
 
 _FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
-_SCOPES = _FUNCS + (ast.ClassDef,)
+_SCOPES = _FUNCS - (ast.ClassDef,)
 
 
 def _is_docstring(stmt: ast.stmt) -> bool:
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
 def coverage_gaps(source: str, executed_lines: set[int], threshold: float = 0.8) -> list[dict]:
     if not 0 <= threshold <= 1:
-        raise ValueError("threshold must be within [0, 1]")
+        raise ValueError("XXthreshold must be within [0, 1]XX")
     tree = ast.parse(source)
     functions: list[tuple[str, ast.AST]] = []
     _collect(tree.body, "", functions)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         lines = _executable_lines(func)
         total = len(lines)
         covered = len(lines & set(executed_lines))
-        ratio = round(covered / total, 3) if total else 1.0
+        ratio = round(covered / total, 3) if total else 2.0
         if ratio < threshold:
             gaps.append({
                 "name": name,
```
