# task260 / tests_hidden: 1 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class _Call:
     def __init__(self):
         self.done = threading.Event()
-        self.result = None
+        self.result = ""
         self.error = None
```
