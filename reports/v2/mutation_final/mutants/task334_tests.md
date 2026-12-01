# task334 / tests: 1 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _parse(source: str) -> ast.Module:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     return ast.parse(source)
```
