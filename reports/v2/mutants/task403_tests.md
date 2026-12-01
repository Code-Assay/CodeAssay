# task403 / tests: 7 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             raise FileNotFoundError(root)
         self.root = os.path.abspath(root)
         self.keep = keep
-        self.path = None
+        self.path = ""
         self._active = False
 
     def __enter__(self):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self.root = os.path.abspath(root)
         self.keep = keep
         self.path = None
-        self._active = False
+        self._active = None
 
     def __enter__(self):
         while True:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         return self
 
     def __exit__(self, exc_type, exc, tb):
-        self._active = False
+        self._active = None
         if self.keep or exc_type is not None:
             Workspace.kept.append(self.path)
         else:
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
 
     def _resolve(self, rel: str) -> str:
         if not self._active:
-            raise RuntimeError("workspace is not active")
+            raise RuntimeError("XXworkspace is not activeXX")
         if os.path.isabs(rel):
             raise ValueError("path must be relative")
         full = os.path.realpath(os.path.join(self.path, rel))
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         if not self._active:
             raise RuntimeError("workspace is not active")
         if os.path.isabs(rel):
-            raise ValueError("path must be relative")
+            raise ValueError("XXpath must be relativeXX")
         full = os.path.realpath(os.path.join(self.path, rel))
         base = os.path.realpath(self.path)
         if full != base and not full.startswith(base + os.sep):
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         full = os.path.realpath(os.path.join(self.path, rel))
         base = os.path.realpath(self.path)
         if full != base and not full.startswith(base + os.sep):
-            raise ValueError("path escapes the workspace")
+            raise ValueError("XXpath escapes the workspaceXX")
         return full
 
     def write(self, rel: str, text: str) -> str:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
 
     def listing(self) -> list:
         if not self._active:
-            raise RuntimeError("workspace is not active")
+            raise RuntimeError("XXworkspace is not activeXX")
         found = []
         for dirpath, _, filenames in os.walk(self.path):
             for name in filenames:
```
