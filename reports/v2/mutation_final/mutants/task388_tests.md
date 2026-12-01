# task388 / tests: 3 surviving mutants

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     buffer: int,
 ) -> list:
     if isinstance(buffer, bool) or not isinstance(buffer, int) or buffer <= 0:
-        raise ValueError("buffer must be a positive int")
+        raise ValueError("XXbuffer must be a positive intXX")
     stages = list(stages)
     for stage in stages:
         if not callable(stage):
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     stages = list(stages)
     for stage in stages:
         if not callable(stage):
-            raise TypeError("every stage must be callable")
+            raise TypeError("XXevery stage must be callableXX")
     if not stages:
         return [item async for item in source]
     queues = [asyncio.Queue(maxsize=buffer) for _ in range(len(stages) + 1)]
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     except BaseException:
         for task in tasks:
             task.cancel()
-        await asyncio.gather(*tasks, return_exceptions=True)
+        await asyncio.gather(*tasks, return_exceptions=False)
         raise
     return results
```
