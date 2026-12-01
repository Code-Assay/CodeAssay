# task329 / tests: 6 surviving mutants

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
