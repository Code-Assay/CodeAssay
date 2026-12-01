# task389 / tests_hidden: 10 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
     def check(self) -> None:
         if self._cancelled:
-            raise OperationCancelled("operation cancelled")
+            raise OperationCancelled("XXoperation cancelledXX")
 
 
 _STOP = object()
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
             raise OperationCancelled("operation cancelled")
 
 
-_STOP = object()
+_STOP = None
 
 
 class TokenPool:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 class TokenPool:
     def __init__(self, workers: int) -> None:
         if isinstance(workers, bool) or not isinstance(workers, int) or workers <= 0:
-            raise ValueError("workers must be a positive int")
+            raise ValueError("XXworkers must be a positive intXX")
         self._queue: queue.SimpleQueue = queue.SimpleQueue()
         self._lock = threading.Lock()
         self._active: dict[Future, CancellationToken] = {}
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         self._queue: queue.SimpleQueue = queue.SimpleQueue()
         self._lock = threading.Lock()
         self._active: dict[Future, CancellationToken] = {}
-        self._shutdown = False
+        self._shutdown = None
         self._threads = [threading.Thread(target=self._run, daemon=True) for _ in range(workers)]
         for thread in self._threads:
             thread.start()
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         self._lock = threading.Lock()
         self._active: dict[Future, CancellationToken] = {}
         self._shutdown = False
-        self._threads = [threading.Thread(target=self._run, daemon=True) for _ in range(workers)]
+        self._threads = [threading.Thread(target=self._run, daemon=False) for _ in range(workers)]
         for thread in self._threads:
             thread.start()
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             if not future.set_running_or_notify_cancel():
                 with self._lock:
                     self._active.pop(future, None)
-                continue
+                break
             if token.is_cancelled:
                 with self._lock:
                     self._active.pop(future, None)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             if token.is_cancelled:
                 with self._lock:
                     self._active.pop(future, None)
-                future.set_exception(OperationCancelled("cancelled before start"))
+                future.set_exception(OperationCancelled("XXcancelled before startXX"))
                 continue
             try:
                 result = fn(token)
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
 
     def submit(self, fn: Callable[[CancellationToken], Any], token: CancellationToken) -> Future:
         if not callable(fn):
-            raise TypeError("fn must be callable")
+            raise TypeError("XXfn must be callableXX")
         if not isinstance(token, CancellationToken):
             raise TypeError("token must be a CancellationToken")
         with self._lock:
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,7 +69,7 @@
         if not callable(fn):
             raise TypeError("fn must be callable")
         if not isinstance(token, CancellationToken):
-            raise TypeError("token must be a CancellationToken")
+            raise TypeError("XXtoken must be a CancellationTokenXX")
         with self._lock:
             if self._shutdown:
                 raise RuntimeError("pool is shut down")
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
             raise TypeError("token must be a CancellationToken")
         with self._lock:
             if self._shutdown:
-                raise RuntimeError("pool is shut down")
+                raise RuntimeError("XXpool is shut downXX")
             future: Future = Future()
             self._active[future] = token
             self._queue.put((fn, token, future))
```
