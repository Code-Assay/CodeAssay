# task330 / tests: 1 surviving mutants

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _parse(source: str) -> ast.Module:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     return ast.parse(source)
```
