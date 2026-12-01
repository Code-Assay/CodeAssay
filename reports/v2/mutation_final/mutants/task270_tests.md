# task270 / tests: 3 surviving mutants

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
