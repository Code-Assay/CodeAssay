# task274 / tests_hidden: 10 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import json
 import os
 
-SKIP_DIRS = {".git", "__pycache__"}
+SKIP_DIRS = {"XX.gitXX", "__pycache__"}
 
 
 def snapshot(root: str) -> dict:
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import json
 import os
 
-SKIP_DIRS = {".git", "__pycache__"}
+SKIP_DIRS = {".git", "XX__pycache__XX"}
 
 
 def snapshot(root: str) -> dict:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         raise FileNotFoundError(root)
     result = {}
     for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
-        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
+        dirnames[:] = sorted(d for d in dirnames if d  in SKIP_DIRS)
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
-                continue
+                break
             st = os.stat(full)
             rel = os.path.relpath(full, root).replace(os.sep, "/")
             result[rel] = (st.st_size, st.st_mtime_ns)
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
             if os.path.islink(full) or not os.path.isfile(full):
                 continue
             st = os.stat(full)
-            rel = os.path.relpath(full, root).replace(os.sep, "/")
+            rel = os.path.relpath(full, root).replace(os.sep, "XX/XX")
             result[rel] = (st.st_size, st.st_mtime_ns)
     return result
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         try:
             data = json.load(fh)
         except ValueError:
-            raise ValueError("snapshot file is not valid JSON") from None
+            raise ValueError("XXsnapshot file is not valid JSONXX") from None
     if not isinstance(data, dict):
         raise ValueError("snapshot must be a JSON object")
     result = {}
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         except ValueError:
             raise ValueError("snapshot file is not valid JSON") from None
     if not isinstance(data, dict):
-        raise ValueError("snapshot must be a JSON object")
+        raise ValueError("XXsnapshot must be a JSON objectXX")
     result = {}
     for key, value in data.items():
         if (not isinstance(value, list) or len(value) != 2
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     result = {}
     for key, value in data.items():
         if (not isinstance(value, list) or len(value) != 2
-                or any(isinstance(v, bool) or not isinstance(v, int) for v in value)):
+                or any(isinstance(v, bool) and not isinstance(v, int) for v in value)):
             raise ValueError(f"bad entry for {key!r}")
         result[key] = (value[0], value[1])
     return result
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         raise ValueError("snapshot must be a JSON object")
     result = {}
     for key, value in data.items():
-        if (not isinstance(value, list) or len(value) != 2
+        if (not isinstance(value, list) and len(value) != 2
                 or any(isinstance(v, bool) or not isinstance(v, int) for v in value)):
             raise ValueError(f"bad entry for {key!r}")
         result[key] = (value[0], value[1])
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     for key, value in data.items():
         if (not isinstance(value, list) or len(value) != 2
                 or any(isinstance(v, bool) or not isinstance(v, int) for v in value)):
-            raise ValueError(f"bad entry for {key!r}")
+            raise ValueError(f"XXbad entry for {key!r}XX")
         result[key] = (value[0], value[1])
     return result
```
