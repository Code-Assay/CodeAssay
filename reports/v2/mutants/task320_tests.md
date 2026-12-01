# task320 / tests: 1 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class UnitOfWork:
     def __init__(self, store: dict) -> None:
         if not isinstance(store, dict):
-            raise TypeError("store must be a dict")
+            raise TypeError("XXstore must be a dictXX")
         self._store = store
         self._new: dict[Any, Any] = {}
         self._dirty: dict[Any, Any] = {}
```
