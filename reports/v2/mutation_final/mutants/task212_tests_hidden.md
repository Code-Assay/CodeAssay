# task212 / tests_hidden: 6 surviving mutants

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

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             out.append((name, node.lineno, _body_count(node)))
             _collect(node.body, name + ".<locals>.", out)
         elif isinstance(node, ast.ClassDef):
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix - node.name + ".", out)
         else:
             _collect(ast.iter_child_nodes(node), prefix, out)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             out.append((name, node.lineno, _body_count(node)))
             _collect(node.body, name + ".<locals>.", out)
         elif isinstance(node, ast.ClassDef):
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix + node.name - ".", out)
         else:
             _collect(ast.iter_child_nodes(node), prefix, out)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             out.append((name, node.lineno, _body_count(node)))
             _collect(node.body, name + ".<locals>.", out)
         elif isinstance(node, ast.ClassDef):
-            _collect(node.body, prefix + node.name + ".", out)
+            _collect(node.body, prefix + node.name + "XX.XX", out)
         else:
             _collect(ast.iter_child_nodes(node), prefix, out)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 
 def long_functions(source: str, max_statements: int = 20) -> list[tuple[str, int, int]]:
     if max_statements < 1:
-        raise ValueError("max_statements must be >= 1")
+        raise ValueError("XXmax_statements must be >= 1XX")
     tree = ast.parse(source)
     found: list[tuple[str, int, int]] = []
     _collect(tree.body, "", found)
```
