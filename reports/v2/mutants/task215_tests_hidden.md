# task215 / tests_hidden: 5 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     return (
         isinstance(node, ast.Call)
         and isinstance(node.func, ast.Attribute)
-        and node.func.attr == "raises"
+        and node.func.attr != "raises"
         and isinstance(node.func.value, ast.Name)
         and node.func.value.id == "pytest"
     )
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     return (
         isinstance(node, ast.Call)
         and isinstance(node.func, ast.Attribute)
-        and node.func.attr == "raises"
+        and node.func.attr == "XXraisesXX"
         and isinstance(node.func.value, ast.Name)
         and node.func.value.id == "pytest"
     )
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         and isinstance(node.func, ast.Attribute)
         and node.func.attr == "raises"
         and isinstance(node.func.value, ast.Name)
-        and node.func.value.id == "pytest"
+        and node.func.value.id != "pytest"
     )
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         and isinstance(node.func, ast.Attribute)
         and node.func.attr == "raises"
         and isinstance(node.func.value, ast.Name)
-        and node.func.value.id == "pytest"
+        and node.func.value.id == "XXpytestXX"
     )
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     for func in _functions(tree.body):
         name = func.name
         if name.startswith("_"):
-            continue
+            break
         line = func.lineno
         if not name.startswith("test_"):
             if _has_assertion(func):
```
