# task343 / tests: 1 surviving mutants

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 
 def unused_functions(source: str) -> list:
     if not isinstance(source, str):
-        raise TypeError("source must be a str")
+        raise TypeError("XXsource must be a strXX")
     tree = ast.parse(source)
     exported = _exported(tree)
     candidates = [n for n in tree.body if isinstance(n, _FUNCS)]
```
