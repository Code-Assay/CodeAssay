# task386 / tests_hidden: 2 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class LRUCache:
     def __init__(self, capacity: int) -> None:
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
-            raise ValueError("capacity must be a positive int")
+            raise ValueError("XXcapacity must be a positive intXX")
         self.capacity = capacity
         self._data: OrderedDict = OrderedDict()
         self._lock = threading.Lock()
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
 
     def get_or_compute(self, key: Any, fn: Callable[[], Any]) -> Any:
         if not callable(fn):
-            raise TypeError("fn must be callable")
+            raise TypeError("XXfn must be callableXX")
         with self._lock:
             found, value = self._lookup(key)
             if found:
```
