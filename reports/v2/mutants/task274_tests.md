# task274 / tests: 4 surviving mutants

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
