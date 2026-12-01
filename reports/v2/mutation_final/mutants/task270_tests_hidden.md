# task270 / tests_hidden: 10 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     backups: int = 1,
     validate: Callable[[str], bool] | None = None,
 ) -> str | None:
-    if backups < 0:
+    if backups <= 0:
         raise ValueError("backups must not be negative")
     directory = os.path.dirname(os.path.abspath(path))
     fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix=".tmp", dir=directory)
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     backups: int = 1,
     validate: Callable[[str], bool] | None = None,
 ) -> str | None:
-    if backups < 0:
+    if backups < 1:
         raise ValueError("backups must not be negative")
     directory = os.path.dirname(os.path.abspath(path))
     fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix=".tmp", dir=directory)
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     validate: Callable[[str], bool] | None = None,
 ) -> str | None:
     if backups < 0:
-        raise ValueError("backups must not be negative")
+        raise ValueError("XXbackups must not be negativeXX")
     directory = os.path.dirname(os.path.abspath(path))
     fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix=".tmp", dir=directory)
     try:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if backups < 0:
         raise ValueError("backups must not be negative")
     directory = os.path.dirname(os.path.abspath(path))
-    fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix=".tmp", dir=directory)
+    fd, temp = tempfile.mkstemp(prefix="." + os.path.basename(path) + ".", suffix="XX.tmpXX", dir=directory)
     try:
         with os.fdopen(fd, "w", encoding="utf-8") as fh:
             writer(fh)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
             fh.flush()
             os.fsync(fh.fileno())
         if validate is not None:
-            with open(temp, "r", encoding="utf-8") as fh:
+            with open(temp, "XXrXX", encoding="utf-8") as fh:
                 content = fh.read()
             if not validate(content):
                 raise ValidationError(f"validation failed for {path}")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
             fh.flush()
             os.fsync(fh.fileno())
         if validate is not None:
-            with open(temp, "r", encoding="utf-8") as fh:
+            with open(temp, "r", encoding="XXutf-8XX") as fh:
                 content = fh.read()
             if not validate(content):
                 raise ValidationError(f"validation failed for {path}")
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
             os.fsync(fh.fileno())
         if validate is not None:
             with open(temp, "r", encoding="utf-8") as fh:
-                content = fh.read()
+                content = None
             if not validate(content):
                 raise ValidationError(f"validation failed for {path}")
     except BaseException:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         if validate is not None:
             with open(temp, "r", encoding="utf-8") as fh:
                 content = fh.read()
-            if not validate(content):
+            if  validate(content):
                 raise ValidationError(f"validation failed for {path}")
     except BaseException:
         try:
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
             with open(temp, "r", encoding="utf-8") as fh:
                 content = fh.read()
             if not validate(content):
-                raise ValidationError(f"validation failed for {path}")
+                raise ValidationError(f"XXvalidation failed for {path}XX")
     except BaseException:
         try:
             os.remove(temp)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         raise
     newest = None
     try:
-        if backups > 0 and os.path.exists(path):
+        if backups >= 0 and os.path.exists(path):
             for i in range(backups - 1, 0, -1):
                 older = f"{path}.bak{i}"
                 if os.path.exists(older):
```
