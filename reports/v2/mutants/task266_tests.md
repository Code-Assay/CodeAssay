# task266 / tests: 4 surviving mutants

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     if not os.path.exists(root):
         raise FileNotFoundError(root)
     if not patterns:
-        raise ValueError("patterns must not be empty")
+        raise ValueError("XXpatterns must not be emptyXX")
     found = []
     stack = [""]
     while stack:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
                 if entry.is_symlink():
                     continue
                 rel = f"{rel_dir}/{entry.name}" if rel_dir else entry.name
-                if entry.is_dir(follow_symlinks=False):
+                if entry.is_dir(follow_symlinks=True):
                     if not _ignored(ignore, rel, entry.name, True):
                         stack.append(rel)
                 elif entry.is_file(follow_symlinks=False):
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
                 if entry.is_dir(follow_symlinks=False):
                     if not _ignored(ignore, rel, entry.name, True):
                         stack.append(rel)
-                elif entry.is_file(follow_symlinks=False):
+                elif entry.is_file(follow_symlinks=True):
                     if _ignored(ignore, rel, entry.name, False):
                         continue
                     if any(_match(p, rel) for p in patterns):
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                     if not _ignored(ignore, rel, entry.name, True):
                         stack.append(rel)
                 elif entry.is_file(follow_symlinks=False):
-                    if _ignored(ignore, rel, entry.name, False):
+                    if _ignored(ignore, rel, entry.name, True):
                         continue
                     if any(_match(p, rel) for p in patterns):
                         found.append(rel)
```
