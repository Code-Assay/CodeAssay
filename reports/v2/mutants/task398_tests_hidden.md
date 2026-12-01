# task398 / tests_hidden: 4 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 import shutil
 
-_RETIRED = re.compile(r"\.old\.(\d+)$")
+_RETIRED = re.compile(r"XX\.old\.(\d+)$XX")
 
 
 def _retired_versions(target: str) -> list:
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 import shutil
 
-_RETIRED = re.compile(r"\.old\.(\d+)$")
+_RETIRED = None
 
 
 def _retired_versions(target: str) -> list:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     return sorted(found)
 
 
-def publish_directory(staging: str, target: str, keep: int = 2):
+def publish_directory(staging: str, target: str, keep: int = 3):
     if not os.path.isdir(staging):
         raise FileNotFoundError(staging)
     if isinstance(keep, bool) or not isinstance(keep, int) or keep < 0:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     if not os.path.isdir(staging):
         raise FileNotFoundError(staging)
     if isinstance(keep, bool) or not isinstance(keep, int) or keep < 0:
-        raise ValueError("keep must be a non-negative int")
+        raise ValueError("XXkeep must be a non-negative intXX")
     retired = None
     versions = _retired_versions(target)
     if os.path.isdir(target):
```
