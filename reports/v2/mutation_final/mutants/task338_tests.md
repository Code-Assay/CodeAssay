# task338 / tests: 1 surviving mutants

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
