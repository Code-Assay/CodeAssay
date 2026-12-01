# task333 / tests_hidden: 7 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 
 def _parse(source: str) -> ast.Module:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     return ast.parse(source)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
             continue
         callee = _callee(node.func)
         if callee in allow:
-            continue
+            break
         for position, arg in enumerate(node.args):
             if _is_bool_literal(arg):
                 found.append((node.lineno, callee, position))
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
                 for param, default in zip(params[len(params) - len(defaults):], defaults):
                     if _is_bool_literal(default):
                         found.append((node.lineno, name, param.arg))
-                visit(node.body, name + ".")
+                visit(node.body, name + "XX.XX")
             elif isinstance(node, ast.ClassDef):
                 visit(node.body, prefix + node.name + ".")
             else:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
                         found.append((node.lineno, name, param.arg))
                 visit(node.body, name + ".")
             elif isinstance(node, ast.ClassDef):
-                visit(node.body, prefix + node.name + ".")
+                visit(node.body, prefix - node.name + ".")
             else:
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
                         found.append((node.lineno, name, param.arg))
                 visit(node.body, name + ".")
             elif isinstance(node, ast.ClassDef):
-                visit(node.body, prefix + node.name + ".")
+                visit(node.body, prefix + node.name - ".")
             else:
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
                         found.append((node.lineno, name, param.arg))
                 visit(node.body, name + ".")
             elif isinstance(node, ast.ClassDef):
-                visit(node.body, prefix + node.name + ".")
+                visit(node.body, prefix + node.name + "XX.XX")
             else:
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
                 for child in ast.iter_child_nodes(node):
                     if isinstance(child, ast.stmt):
                         visit([child], prefix)
-                    elif isinstance(getattr(child, "body", None), list):
+                    elif isinstance(getattr(child, "XXbodyXX", None), list):
                         visit(child.body, prefix)
 
     visit(tree.body, "")
```
