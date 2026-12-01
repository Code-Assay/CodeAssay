# task387 / tests_hidden: 4 surviving mutants

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
     def _add(self, due: float, interval: float | None, fn: Callable[[], Any]) -> int:
         if not callable(fn):
-            raise TypeError("fn must be callable")
+            raise TypeError("XXfn must be callableXX")
         job_id = self._next_id
         self._next_id += 1
         self._jobs[job_id] = [due, interval, fn]
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
     def every(self, interval: float, fn: Callable[[], Any]) -> int:
         if not _is_number(interval) or interval <= 0:
-            raise ValueError("interval must be a positive number")
+            raise ValueError("XXinterval must be a positive numberXX")
         return self._add(self._clock() + interval, interval, fn)
 
     def once(self, delay: float, fn: Callable[[], Any]) -> int:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
     def once(self, delay: float, fn: Callable[[], Any]) -> int:
         if not _is_number(delay) or delay < 0:
-            raise ValueError("delay must be a non-negative number")
+            raise ValueError("XXdelay must be a non-negative numberXX")
         return self._add(self._clock() + delay, None, fn)
 
     def cancel(self, job_id: int) -> bool:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         for job_id in due_ids:
             job = self._jobs.get(job_id)
             if job is None:  # cancelled by an earlier job of this same call
-                continue
+                break
             executed.append(job_id)
             try:
                 job[2]()
```
