# task329 / tests_hidden: 24 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _is_raises(call: ast.expr) -> bool:
-    if not isinstance(call, ast.Call):
+    if  isinstance(call, ast.Call):
         return False
     func = call.func
     if isinstance(func, ast.Attribute):
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _is_raises(call: ast.expr) -> bool:
     if not isinstance(call, ast.Call):
-        return False
+        return True
     func = call.func
     if isinstance(func, ast.Attribute):
         return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _is_raises(call: ast.expr) -> bool:
     if not isinstance(call, ast.Call):
         return False
-    func = call.func
+    func = None
     if isinstance(func, ast.Attribute):
         return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
     return isinstance(func, ast.Name) and func.id == "raises"
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Attribute):
-        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
+        return func.attr != "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
     return isinstance(func, ast.Name) and func.id == "raises"
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Attribute):
-        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
+        return func.attr == "XXraisesXX" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
     return isinstance(func, ast.Name) and func.id == "raises"
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Attribute):
-        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
+        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id != "pytest"
     return isinstance(func, ast.Name) and func.id == "raises"
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Attribute):
-        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
+        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "XXpytestXX"
     return isinstance(func, ast.Name) and func.id == "raises"
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Attribute):
-        return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
+        return func.attr == "raises" or isinstance(func.value, ast.Name) and func.value.id == "pytest"
     return isinstance(func, ast.Name) and func.id == "raises"
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     func = call.func
     if isinstance(func, ast.Attribute):
         return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
-    return isinstance(func, ast.Name) and func.id == "raises"
+    return isinstance(func, ast.Name) and func.id != "raises"
 
 
 def _count(body: list) -> int:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     func = call.func
     if isinstance(func, ast.Attribute):
         return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
-    return isinstance(func, ast.Name) and func.id == "raises"
+    return isinstance(func, ast.Name) and func.id == "XXraisesXX"
 
 
 def _count(body: list) -> int:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     func = call.func
     if isinstance(func, ast.Attribute):
         return func.attr == "raises" and isinstance(func.value, ast.Name) and func.value.id == "pytest"
-    return isinstance(func, ast.Name) and func.id == "raises"
+    return isinstance(func, ast.Name) or func.id == "raises"
 
 
 def _count(body: list) -> int:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     while stack:
         node = stack.pop()
         if isinstance(node, _FUNCS + (ast.ClassDef,)):
-            continue
+            break
         if isinstance(node, ast.Assert):
             total += 1
         elif isinstance(node, (ast.With, ast.AsyncWith)):
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if isinstance(node, ast.Assert):
             total += 1
         elif isinstance(node, (ast.With, ast.AsyncWith)):
-            total += sum(1 for item in node.items if _is_raises(item.context_expr))
+            total = sum(1 for item in node.items if _is_raises(item.context_expr))
         for child in ast.iter_child_nodes(node):
             if isinstance(child, ast.stmt) or isinstance(child, (ast.ExceptHandler, ast.match_case)):
                 stack.append(child)
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if isinstance(node, ast.Assert):
             total += 1
         elif isinstance(node, (ast.With, ast.AsyncWith)):
-            total += sum(1 for item in node.items if _is_raises(item.context_expr))
+            total -= sum(1 for item in node.items if _is_raises(item.context_expr))
         for child in ast.iter_child_nodes(node):
             if isinstance(child, ast.stmt) or isinstance(child, (ast.ExceptHandler, ast.match_case)):
                 stack.append(child)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if isinstance(node, ast.Assert):
             total += 1
         elif isinstance(node, (ast.With, ast.AsyncWith)):
-            total += sum(1 for item in node.items if _is_raises(item.context_expr))
+            total += sum(2 for item in node.items if _is_raises(item.context_expr))
         for child in ast.iter_child_nodes(node):
             if isinstance(child, ast.stmt) or isinstance(child, (ast.ExceptHandler, ast.match_case)):
                 stack.append(child)
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         elif isinstance(node, (ast.With, ast.AsyncWith)):
             total += sum(1 for item in node.items if _is_raises(item.context_expr))
         for child in ast.iter_child_nodes(node):
-            if isinstance(child, ast.stmt) or isinstance(child, (ast.ExceptHandler, ast.match_case)):
+            if isinstance(child, ast.stmt) and isinstance(child, (ast.ExceptHandler, ast.match_case)):
                 stack.append(child)
     return total
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             yield node.name, node
         elif isinstance(node, ast.ClassDef):
             for item in node.body:
-                if isinstance(item, _FUNCS) and item.name.startswith("test_"):
+                if isinstance(item, _FUNCS) or item.name.startswith("test_"):
                     yield f"{node.name}.{item.name}", item
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
                     yield f"{node.name}.{item.name}", item
 
 
-def assertion_density(source: str, min_asserts: int = 1) -> dict:
+def assertion_density(source: str, min_asserts: int = 2) -> dict:
     if not isinstance(source, str):
         raise TypeError("source must be a str")
     if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def assertion_density(source: str, min_asserts: int = 1) -> dict:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
         raise ValueError("min_asserts must be a non-negative int")
     tree = ast.parse(source)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 def assertion_density(source: str, min_asserts: int = 1) -> dict:
     if not isinstance(source, str):
         raise TypeError("source must be a str")
-    if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
+    if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts <= 0:
         raise ValueError("min_asserts must be a non-negative int")
     tree = ast.parse(source)
     per_test = {name: _count(node.body) for name, node in _tests(tree)}
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 def assertion_density(source: str, min_asserts: int = 1) -> dict:
     if not isinstance(source, str):
         raise TypeError("source must be a str")
-    if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
+    if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 1:
         raise ValueError("min_asserts must be a non-negative int")
     tree = ast.parse(source)
     per_test = {name: _count(node.body) for name, node in _tests(tree)}
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
 def assertion_density(source: str, min_asserts: int = 1) -> dict:
     if not isinstance(source, str):
         raise TypeError("source must be a str")
-    if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
+    if isinstance(min_asserts, bool) and not isinstance(min_asserts, int) or min_asserts < 0:
         raise ValueError("min_asserts must be a non-negative int")
     tree = ast.parse(source)
     per_test = {name: _count(node.body) for name, node in _tests(tree)}
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if not isinstance(source, str):
         raise TypeError("source must be a str")
     if isinstance(min_asserts, bool) or not isinstance(min_asserts, int) or min_asserts < 0:
-        raise ValueError("min_asserts must be a non-negative int")
+        raise ValueError("XXmin_asserts must be a non-negative intXX")
     tree = ast.parse(source)
     per_test = {name: _count(node.body) for name, node in _tests(tree)}
     mean = round(sum(per_test.values()) / len(per_test), 2) if per_test else 0.0
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,6 +47,6 @@
     tree = ast.parse(source)
     per_test = {name: _count(node.body) for name, node in _tests(tree)}
     mean = round(sum(per_test.values()) / len(per_test), 2) if per_test else 0.0
-    weak = sorted(name for name, count in per_test.items() if count < min_asserts)
+    weak = sorted(name for name, count in per_test.items() if count <= min_asserts)
     return {"per_test": per_test, "mean": mean, "weak": weak}
```
