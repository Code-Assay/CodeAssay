# task331 / tests: 3 surviving mutants

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if isinstance(node, ast.Import):
         return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
-        return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
+        return bool(node.module) and node.module.split("XX.XX")[0] in DEBUG_MODULES
     return False
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
         return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
         return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
-    return False
+    return True
 
 
 def debug_leftovers(source: str) -> list:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
 def debug_leftovers(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     found = []
     for node in ast.walk(tree):
```
