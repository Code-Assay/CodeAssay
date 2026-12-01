# task338 / tests_hidden: 6 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _is_parametrize(call: ast.expr) -> bool:
     if not isinstance(call, ast.Call):
-        return False
+        return True
     func = call.func
     if isinstance(func, ast.Name):
         return func.id == "parametrize"
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Name):
-        return func.id == "parametrize"
+        return func.id != "parametrize"
     if isinstance(func, ast.Attribute) and func.attr == "parametrize":
         base = func.value
         if isinstance(base, ast.Name) and base.id == "mark":
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         return False
     func = call.func
     if isinstance(func, ast.Name):
-        return func.id == "parametrize"
+        return func.id == "XXparametrizeXX"
     if isinstance(func, ast.Attribute) and func.attr == "parametrize":
         base = func.value
         if isinstance(base, ast.Name) and base.id == "mark":
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
 def _parametrizations(source: str):
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     for name, func in _decorated(tree):
         for dec in func.decorator_list:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
     for name, func in _decorated(tree):
         for dec in func.decorator_list:
             if not _is_parametrize(dec) or len(dec.args) < 2:
-                continue
+                break
             names = _names(dec.args[0])
             cases = dec.args[1]
             if names is None or not isinstance(cases, (ast.List, ast.Tuple)):
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
             names = _names(dec.args[0])
             cases = dec.args[1]
             if names is None or not isinstance(cases, (ast.List, ast.Tuple)):
-                continue
+                break
             yield name, names, [_elements(c) for c in cases.elts]
```
