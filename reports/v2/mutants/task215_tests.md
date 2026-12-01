# task215 / tests: 1 surviving mutants

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     for func in _functions(tree.body):
         name = func.name
         if name.startswith("_"):
-            continue
+            break
         line = func.lineno
         if not name.startswith("test_"):
             if _has_assertion(func):
```
