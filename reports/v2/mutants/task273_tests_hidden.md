# task273 / tests_hidden: 8 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def resolve_in_sandbox(root: str, user_path: str) -> str:
-    if not isinstance(root, str) or not isinstance(user_path, str):
+    if not isinstance(root, str) and not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
     if "\x00" in user_path or "\x00" in root:
         raise ValueError("path contains a NUL character")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def resolve_in_sandbox(root: str, user_path: str) -> str:
     if not isinstance(root, str) or not isinstance(user_path, str):
-        raise TypeError("root and user_path must be str")
+        raise TypeError("XXroot and user_path must be strXX")
     if "\x00" in user_path or "\x00" in root:
         raise ValueError("path contains a NUL character")
     root_real = os.path.realpath(root)
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def resolve_in_sandbox(root: str, user_path: str) -> str:
     if not isinstance(root, str) or not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
-    if "\x00" in user_path or "\x00" in root:
+    if "XX\x00XX" in user_path or "\x00" in root:
         raise ValueError("path contains a NUL character")
     root_real = os.path.realpath(root)
     relative = user_path.lstrip("/").lstrip(os.sep)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def resolve_in_sandbox(root: str, user_path: str) -> str:
     if not isinstance(root, str) or not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
-    if "\x00" in user_path or "\x00" in root:
+    if "\x00" in user_path or "XX\x00XX" in root:
         raise ValueError("path contains a NUL character")
     root_real = os.path.realpath(root)
     relative = user_path.lstrip("/").lstrip(os.sep)
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def resolve_in_sandbox(root: str, user_path: str) -> str:
     if not isinstance(root, str) or not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
-    if "\x00" in user_path or "\x00" in root:
+    if "\x00" in user_path and "\x00" in root:
         raise ValueError("path contains a NUL character")
     root_real = os.path.realpath(root)
     relative = user_path.lstrip("/").lstrip(os.sep)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if not isinstance(root, str) or not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
     if "\x00" in user_path or "\x00" in root:
-        raise ValueError("path contains a NUL character")
+        raise ValueError("XXpath contains a NUL characterXX")
     root_real = os.path.realpath(root)
     relative = user_path.lstrip("/").lstrip(os.sep)
     candidate = os.path.realpath(os.path.join(root_real, relative))
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if "\x00" in user_path or "\x00" in root:
         raise ValueError("path contains a NUL character")
     root_real = os.path.realpath(root)
-    relative = user_path.lstrip("/").lstrip(os.sep)
+    relative = user_path.lstrip("XX/XX").lstrip(os.sep)
     candidate = os.path.realpath(os.path.join(root_real, relative))
     if not is_inside(root_real, candidate):
         raise SandboxEscape(f"{user_path!r} resolves outside {root!r}")
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,6 +20,6 @@
     relative = user_path.lstrip("/").lstrip(os.sep)
     candidate = os.path.realpath(os.path.join(root_real, relative))
     if not is_inside(root_real, candidate):
-        raise SandboxEscape(f"{user_path!r} resolves outside {root!r}")
+        raise SandboxEscape(f"XX{user_path!r} resolves outside {root!r}XX")
     return candidate
```
