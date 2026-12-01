# task239 / tests: 5 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 ALPHABETS = {
     "lower": "abcdefghijklmnopqrstuvwxyz",
-    "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
+    "upper": "XXABCDEFGHIJKLMNOPQRSTUVWXYZXX",
     "digit": "0123456789",
     "symbol": "!@#$%^&*()-_=+",
 }
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 def _check_classes(classes) -> tuple[str, ...]:
     classes = tuple(classes)
     if not classes:
-        raise ValueError("at least one class is required")
+        raise ValueError("XXat least one class is requiredXX")
     for name in classes:
         if name not in ALPHABETS:
             raise ValueError(f"unknown class: {name}")
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         raise ValueError("at least one class is required")
     for name in classes:
         if name not in ALPHABETS:
-            raise ValueError(f"unknown class: {name}")
+            raise ValueError(f"XXunknown class: {name}XX")
     if len(set(classes)) != len(classes):
         raise ValueError("duplicate class name")
     return classes
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if name not in ALPHABETS:
             raise ValueError(f"unknown class: {name}")
     if len(set(classes)) != len(classes):
-        raise ValueError("duplicate class name")
+        raise ValueError("XXduplicate class nameXX")
     return classes
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
 def generate_password(length: int, classes=DEFAULT_CLASSES, rng=None) -> str:
     classes = _check_classes(classes)
     if not isinstance(length, int) or isinstance(length, bool) or length < len(classes):
-        raise ValueError("length must be an int of at least len(classes)")
+        raise ValueError("XXlength must be an int of at least len(classes)XX")
     if rng is None:
         rng = secrets.SystemRandom()
     union = "".join(ALPHABETS[name] for name in classes)
```
