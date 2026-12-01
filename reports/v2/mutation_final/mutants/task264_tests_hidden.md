# task264 / tests_hidden: 1 surviving mutants

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         while True:
             current = self._ref.get()
             if not current:
-                raise IndexError("pop from empty stack")
+                raise IndexError("XXpop from empty stackXX")
             if self._ref.compare_and_set(current, current[1:]):
                 return current[0]
```
