# task239 / tests_hidden: 15 surviving mutants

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

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     "lower": "abcdefghijklmnopqrstuvwxyz",
     "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
     "digit": "0123456789",
-    "symbol": "!@#$%^&*()-_=+",
+    "XXsymbolXX": "!@#$%^&*()-_=+",
 }
 DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     "lower": "abcdefghijklmnopqrstuvwxyz",
     "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
     "digit": "0123456789",
-    "symbol": "!@#$%^&*()-_=+",
+    "symbol": "XX!@#$%^&*()-_=+XX",
 }
 DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     "digit": "0123456789",
     "symbol": "!@#$%^&*()-_=+",
 }
-DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
+DEFAULT_CLASSES = ("XXlowerXX", "upper", "digit", "symbol")
 
 
 def _check_classes(classes) -> tuple[str, ...]:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     "digit": "0123456789",
     "symbol": "!@#$%^&*()-_=+",
 }
-DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
+DEFAULT_CLASSES = ("lower", "XXupperXX", "digit", "symbol")
 
 
 def _check_classes(classes) -> tuple[str, ...]:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     "digit": "0123456789",
     "symbol": "!@#$%^&*()-_=+",
 }
-DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
+DEFAULT_CLASSES = ("lower", "upper", "XXdigitXX", "symbol")
 
 
 def _check_classes(classes) -> tuple[str, ...]:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     "digit": "0123456789",
     "symbol": "!@#$%^&*()-_=+",
 }
-DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
+DEFAULT_CLASSES = ("lower", "upper", "digit", "XXsymbolXX")
 
 
 def _check_classes(classes) -> tuple[str, ...]:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     "digit": "0123456789",
     "symbol": "!@#$%^&*()-_=+",
 }
-DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")
+DEFAULT_CLASSES = None
 
 
 def _check_classes(classes) -> tuple[str, ...]:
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

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
 def generate_password(length: int, classes=DEFAULT_CLASSES, rng=None) -> str:
     classes = _check_classes(classes)
-    if not isinstance(length, int) or isinstance(length, bool) or length < len(classes):
+    if not isinstance(length, int) or isinstance(length, bool) or length <= len(classes):
         raise ValueError("length must be an int of at least len(classes)")
     if rng is None:
         rng = secrets.SystemRandom()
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

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if not isinstance(length, int) or isinstance(length, bool) or length < len(classes):
         raise ValueError("length must be an int of at least len(classes)")
     if rng is None:
-        rng = secrets.SystemRandom()
+        rng = None
     union = "".join(ALPHABETS[name] for name in classes)
     chars = [rng.choice(ALPHABETS[name]) for name in classes]
     chars.extend(rng.choice(union) for _ in range(length - len(classes)))
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         raise ValueError("length must be an int of at least len(classes)")
     if rng is None:
         rng = secrets.SystemRandom()
-    union = "".join(ALPHABETS[name] for name in classes)
+    union = "XXXX".join(ALPHABETS[name] for name in classes)
     chars = [rng.choice(ALPHABETS[name]) for name in classes]
     chars.extend(rng.choice(union) for _ in range(length - len(classes)))
     rng.shuffle(chars)
```
