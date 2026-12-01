# task257 / tests_hidden: 10 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class PipelineError(RuntimeError):
     def __init__(self, stage_index, item_index, cause):
         super().__init__(
-            "stage %d failed on item %d: %r" % (stage_index, item_index, cause)
+            "XXstage %d failed on item %d: %rXX" % (stage_index, item_index, cause)
         )
         self.stage_index = stage_index
         self.item_index = item_index
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 
 def _run_stage(stage, items, workers, stage_index):
-    if workers < 1:
+    if workers <= 1:
         raise ValueError("workers must be >= 1")
     if not callable(stage):
         raise TypeError("stage must be callable")
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 
 def _run_stage(stage, items, workers, stage_index):
-    if workers < 1:
+    if workers < 2:
         raise ValueError("workers must be >= 1")
     if not callable(stage):
         raise TypeError("stage must be callable")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
 def _run_stage(stage, items, workers, stage_index):
     if workers < 1:
-        raise ValueError("workers must be >= 1")
+        raise ValueError("XXworkers must be >= 1XX")
     if not callable(stage):
         raise TypeError("stage must be callable")
     with ThreadPoolExecutor(max_workers=workers) as executor:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if workers < 1:
         raise ValueError("workers must be >= 1")
     if not callable(stage):
-        raise TypeError("stage must be callable")
+        raise TypeError("XXstage must be callableXX")
     with ThreadPoolExecutor(max_workers=workers) as executor:
         futures = [executor.submit(stage, item) for item in items]
     results = []
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
 
 
 class Pipeline:
-    def __init__(self, stages, workers=4):
+    def __init__(self, stages, workers=5):
         if workers < 1:
             raise ValueError("workers must be >= 1")
         stages = list(stages)
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 
 class Pipeline:
     def __init__(self, stages, workers=4):
-        if workers < 1:
+        if workers <= 1:
             raise ValueError("workers must be >= 1")
         stages = list(stages)
         for stage in stages:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 
 class Pipeline:
     def __init__(self, stages, workers=4):
-        if workers < 1:
+        if workers < 2:
             raise ValueError("workers must be >= 1")
         stages = list(stages)
         for stage in stages:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
 class Pipeline:
     def __init__(self, stages, workers=4):
         if workers < 1:
-            raise ValueError("workers must be >= 1")
+            raise ValueError("XXworkers must be >= 1XX")
         stages = list(stages)
         for stage in stages:
             if not callable(stage):
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
         stages = list(stages)
         for stage in stages:
             if not callable(stage):
-                raise TypeError("every stage must be callable")
+                raise TypeError("XXevery stage must be callableXX")
         self.stages = stages
         self.workers = workers
```
