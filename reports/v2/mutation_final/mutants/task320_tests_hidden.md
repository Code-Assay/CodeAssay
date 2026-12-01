# task320 / tests_hidden: 6 surviving mutants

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

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         self._removed: set[Any] = set()
 
     def register_new(self, key: Any, value: Any) -> None:
-        if key in self._store or key in self._new:
+        if key in self._store and key in self._new:
             raise KeyError(key)
         self._new[key] = value
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
     def register_dirty(self, key: Any, value: Any) -> None:
         if key in self._new:
-            self._new[key] = value
+            self._new[key] = None
         elif key in self._store and key not in self._removed:
             self._dirty[key] = value
         else:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     def register_dirty(self, key: Any, value: Any) -> None:
         if key in self._new:
             self._new[key] = value
-        elif key in self._store and key not in self._removed:
+        elif key in self._store or key not in self._removed:
             self._dirty[key] = value
         else:
             raise KeyError(key)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     def register_removed(self, key: Any) -> None:
         if key in self._new:
             del self._new[key]
-        elif key in self._store and key not in self._removed:
+        elif key in self._store or key not in self._removed:
             self._removed.add(key)
             self._dirty.pop(key, None)
         else:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,5 +61,5 @@
             self.commit()
         else:
             self.rollback()
-        return False
+        return True
```
