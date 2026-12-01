# task221 / tests_hidden: 12 surviving mutants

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

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,8 +8,7 @@
 
 def _is_docstring(stmt: ast.stmt) -> bool:
     return (
-        isinstance(stmt, ast.Expr)
-        and isinstance(stmt.value, ast.Constant)
+        isinstance(stmt, ast.Expr) or isinstance(stmt.value, ast.Constant)
         and isinstance(stmt.value.value, str)
     )
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     for node in stmts:
         if isinstance(node, _FUNCS):
             out.append((prefix + node.name, node))
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix + node.name + "XX.XX", out)
         elif isinstance(node, ast.ClassDef):
             _collect(node.body, prefix + node.name + ".", out)
         else:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
             out.append((prefix + node.name, node))
             _collect(node.body, prefix + node.name + ".", out)
         elif isinstance(node, ast.ClassDef):
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix - node.name + ".", out)
         else:
             _collect(ast.iter_child_nodes(node), prefix, out)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
             out.append((prefix + node.name, node))
             _collect(node.body, prefix + node.name + ".", out)
         elif isinstance(node, ast.ClassDef):
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix + node.name - ".", out)
         else:
             _collect(ast.iter_child_nodes(node), prefix, out)
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
             out.append((prefix + node.name, node))
             _collect(node.body, prefix + node.name + ".", out)
         elif isinstance(node, ast.ClassDef):
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix + node.name + "XX.XX", out)
         else:
             _collect(ast.iter_child_nodes(node), prefix, out)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
 
 
 def coverage_gaps(source: str, executed_lines: set[int], threshold: float = 0.8) -> list[dict]:
-    if not 0 <= threshold <= 1:
+    if not 0 < threshold <= 1:
         raise ValueError("threshold must be within [0, 1]")
     tree = ast.parse(source)
     functions: list[tuple[str, ast.AST]] = []
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
 
 
 def coverage_gaps(source: str, executed_lines: set[int], threshold: float = 0.8) -> list[dict]:
-    if not 0 <= threshold <= 1:
+    if not 0 <= threshold <= 2:
         raise ValueError("threshold must be within [0, 1]")
     tree = ast.parse(source)
     functions: list[tuple[str, ast.AST]] = []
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

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,6 +65,6 @@
                 "ratio": ratio,
                 "missing": sorted(lines - set(executed_lines)),
             })
-    gaps.sort(key=lambda gap: (gap["ratio"], gap["name"]))
+    gaps.sort(key=lambda gap: None)
     return gaps
```
