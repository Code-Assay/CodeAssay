# task261 / tests_hidden: 10 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _check_int(value, name):
     if isinstance(value, bool) or not isinstance(value, int):
-        raise TypeError("%s must be an int" % name)
+        raise TypeError("XX%s must be an intXX" % name)
 
 
 class PriorityScheduler:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _check_int(value, name):
     if isinstance(value, bool) or not isinstance(value, int):
-        raise TypeError("%s must be an int" % name)
+        raise TypeError("%s must be an int" / name)
 
 
 class PriorityScheduler:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         self._lock = threading.Lock()
         self._heap = []
         self._next_id = 1
-        self._started = False
+        self._started = None
 
     def submit(self, priority, fn, *args):
         _check_int(priority, "priority")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         self._started = False
 
     def submit(self, priority, fn, *args):
-        _check_int(priority, "priority")
+        _check_int(priority, "XXpriorityXX")
         with self._lock:
             if self._started:
                 raise RuntimeError("scheduler already started")
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         _check_int(priority, "priority")
         with self._lock:
             if self._started:
-                raise RuntimeError("scheduler already started")
+                raise RuntimeError("XXscheduler already startedXX")
             task_id = self._next_id
             self._next_id += 1
             heapq.heappush(self._heap, (priority, task_id, fn, args))
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
         with self._lock:
             return [(priority, task_id) for priority, task_id, _, _ in sorted(self._heap)]
 
-    def run(self, workers=1):
+    def run(self, workers=2):
         _check_int(workers, "workers")
         if workers < 1:
             raise ValueError("workers must be >= 1")
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
             return [(priority, task_id) for priority, task_id, _, _ in sorted(self._heap)]
 
     def run(self, workers=1):
-        _check_int(workers, "workers")
+        _check_int(workers, "XXworkersXX")
         if workers < 1:
             raise ValueError("workers must be >= 1")
         with self._lock:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     def run(self, workers=1):
         _check_int(workers, "workers")
         if workers < 1:
-            raise ValueError("workers must be >= 1")
+            raise ValueError("XXworkers must be >= 1XX")
         with self._lock:
             if self._started:
                 raise RuntimeError("scheduler already started")
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
             raise ValueError("workers must be >= 1")
         with self._lock:
             if self._started:
-                raise RuntimeError("scheduler already started")
+                raise RuntimeError("XXscheduler already startedXX")
             self._started = True
         results = {}
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
                 try:
                     outcome = fn(*args)
                 except Exception as exc:
-                    outcome = exc
+                    outcome = None
                 with self._lock:
                     results[task_id] = outcome
```
