# task393 / tests_hidden: 8 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class Worker:
     def __init__(self, target, name=None):
         if not callable(target):
-            raise TypeError("target must be callable")
+            raise TypeError("XXtarget must be callableXX")
         self._target = target
         self._name = name
         self._thread = None
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         if not callable(target):
             raise TypeError("target must be callable")
         self._target = target
-        self._name = name
+        self._name = None
         self._thread = None
         self._event = None
         self._result = None
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     def start(self) -> None:
         with self._lock:
             if self._thread is not None:
-                raise RuntimeError("worker already started")
+                raise RuntimeError("XXworker already startedXX")
             self._event = threading.Event()
             self._thread = threading.Thread(target=self._run, name=self._name, daemon=True)
             self._thread.start()
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
             if self._thread is not None:
                 raise RuntimeError("worker already started")
             self._event = threading.Event()
-            self._thread = threading.Thread(target=self._run, name=self._name, daemon=True)
+            self._thread = threading.Thread(target=self._run, name=self._name, daemon=False)
             self._thread.start()
 
     def stop(self, timeout=None) -> bool:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
             self._thread.start()
 
     def stop(self, timeout=None) -> bool:
-        if timeout is not None and timeout < 0:
+        if timeout is not None and timeout <= 0:
             raise ValueError("timeout must be >= 0")
         if self._thread is None:
             return True
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
             self._thread.start()
 
     def stop(self, timeout=None) -> bool:
-        if timeout is not None and timeout < 0:
+        if timeout is not None and timeout < 1:
             raise ValueError("timeout must be >= 0")
         if self._thread is None:
             return True
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
     def stop(self, timeout=None) -> bool:
         if timeout is not None and timeout < 0:
-            raise ValueError("timeout must be >= 0")
+            raise ValueError("XXtimeout must be >= 0XX")
         if self._thread is None:
             return True
         self._event.set()
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
     @property
     def is_running(self) -> bool:
-        return self._thread is not None and self._thread.is_alive()
+        return self._thread is  None and self._thread.is_alive()
 
     @property
     def result(self):
```
