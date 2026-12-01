# task336 / tests_hidden: 15 surviving mutants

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

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if isinstance(node, ast.Constant) and isinstance(node.value, str):
         return True
     if isinstance(node, ast.JoinedStr):
-        return True
+        return False
     if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "str":
         return True
     if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and isinstance(node.left, ast.Name):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         return True
     if isinstance(node, ast.JoinedStr):
         return True
-    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "str":
+    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id != "str":
         return True
     if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and isinstance(node.left, ast.Name):
         return node.left.id in strings
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         return True
     if isinstance(node, ast.JoinedStr):
         return True
-    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "str":
+    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "XXstrXX":
         return True
     if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and isinstance(node.left, ast.Name):
         return node.left.id in strings
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if isinstance(node, ast.JoinedStr):
         return True
     if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "str":
-        return True
+        return False
     if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add) and isinstance(node.left, ast.Name):
         return node.left.id in strings
     return False
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 def _walk(body: list, strings: set, in_loop: bool, found: list) -> None:
     for stmt in body:
         if isinstance(stmt, _SCOPES):
-            continue
+            break
         if isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
             name = stmt.target.id
             if name in strings:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         if isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
             name = stmt.target.id
             if name in strings:
-                if in_loop and isinstance(stmt.op, ast.Add):
+                if in_loop or isinstance(stmt.op, ast.Add):
                     found.append((stmt.lineno, name))
                 if not isinstance(stmt.op, ast.Add):
                     strings.discard(name)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
                 if not isinstance(target, ast.Name):
                     for name in _names(target):
                         strings.discard(name)
-                    continue
+                    break
                 name = target.id
                 self_concat = (isinstance(value, ast.BinOp) and isinstance(value.op, ast.Add)
                                and isinstance(value.left, ast.Name) and value.left.id == name)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
             if stmt.value is not None and _is_string_value(stmt.value, strings):
                 strings.add(stmt.target.id)
-            elif stmt.value is not None:
+            elif stmt.value is  None:
                 strings.discard(stmt.target.id)
             continue
         if isinstance(stmt, _LOOPS):
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
             continue
         if isinstance(stmt, (ast.With, ast.AsyncWith)):
             for item in stmt.items:
-                if item.optional_vars is not None:
+                if item.optional_vars is  None:
                     for name in _names(item.optional_vars):
                         strings.discard(name)
             _walk(stmt.body, strings, in_loop, found)
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
                     for name in _names(item.optional_vars):
                         strings.discard(name)
             _walk(stmt.body, strings, in_loop, found)
-            continue
+            break
         if isinstance(stmt, _TRIES):
             _walk(stmt.body, strings, in_loop, found)
             for handler in stmt.handlers:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,7 +74,7 @@
                 _walk(handler.body, strings, in_loop, found)
             _walk(stmt.orelse, strings, in_loop, found)
             _walk(stmt.finalbody, strings, in_loop, found)
-            continue
+            break
         for field in ("body", "orelse"):
             children = getattr(stmt, field, None)
             if isinstance(children, list):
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

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -100,7 +100,7 @@
         raise TypeError("source must be a str")
     tree = ast.parse(source)
     found: list = []
-    _walk(tree.body, set(), False, found)
+    _walk(tree.body, set(), True, found)
     for node in ast.walk(tree):
         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
             _walk(node.body, set(), False, found)
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -103,6 +103,6 @@
     _walk(tree.body, set(), False, found)
     for node in ast.walk(tree):
         if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
-            _walk(node.body, set(), False, found)
+            _walk(node.body, set(), True, found)
     return sorted(set(found))
```
