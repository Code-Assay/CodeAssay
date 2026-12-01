# task331 / tests_hidden: 8 surviving mutants

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
                 return None
             return "print"
         if func.id == "breakpoint":
-            return "breakpoint"
+            return "XXbreakpointXX"
     if (isinstance(func, ast.Attribute) and func.attr == "set_trace"
             and isinstance(func.value, ast.Name) and func.value.id in DEBUG_MODULES):
         return "set_trace"
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
 
 def _import_is_debug(node) -> bool:
     if isinstance(node, ast.Import):
-        return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
+        return any(alias.name.split("XX.XX")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
         return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
     return False
```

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

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if isinstance(node, ast.Import):
         return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
-        return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
+        return bool(node.module) and node.module.split(".")[1] in DEBUG_MODULES
     return False
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if isinstance(node, ast.Import):
         return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
-        return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
+        return bool(node.module) and node.module.split(".")[0] not in DEBUG_MODULES
     return False
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     if isinstance(node, ast.Import):
         return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
-        return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
+        return bool(node.module) or node.module.split(".")[0] in DEBUG_MODULES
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
