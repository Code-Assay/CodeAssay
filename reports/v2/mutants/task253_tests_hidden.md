# task253 / tests_hidden: 9 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def validate_hostname(name: str) -> str:
     if not isinstance(name, str):
-        raise TypeError("hostname must be a str")
+        raise TypeError("XXhostname must be a strXX")
     if not name.isascii():
         raise ValueError("hostname contains non-ASCII characters")
     if name.endswith("."):
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if not isinstance(name, str):
         raise TypeError("hostname must be a str")
     if not name.isascii():
-        raise ValueError("hostname contains non-ASCII characters")
+        raise ValueError("XXhostname contains non-ASCII charactersXX")
     if name.endswith("."):
         name = name[:-1]
     if not 1 <= len(name) <= 253:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         raise ValueError("hostname contains non-ASCII characters")
     if name.endswith("."):
         name = name[:-1]
-    if not 1 <= len(name) <= 253:
+    if not 2 <= len(name) <= 253:
         raise ValueError("hostname length must be 1 to 253 characters")
     labels = name.split(".")
     for label in labels:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         raise ValueError("hostname contains non-ASCII characters")
     if name.endswith("."):
         name = name[:-1]
-    if not 1 <= len(name) <= 253:
+    if not 1 < len(name) <= 253:
         raise ValueError("hostname length must be 1 to 253 characters")
     labels = name.split(".")
     for label in labels:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if name.endswith("."):
         name = name[:-1]
     if not 1 <= len(name) <= 253:
-        raise ValueError("hostname length must be 1 to 253 characters")
+        raise ValueError("XXhostname length must be 1 to 253 charactersXX")
     labels = name.split(".")
     for label in labels:
         if not _LABEL.fullmatch(label):
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     labels = name.split(".")
     for label in labels:
         if not _LABEL.fullmatch(label):
-            raise ValueError(f"invalid label: {label!r}")
+            raise ValueError(f"XXinvalid label: {label!r}XX")
     if not any(ch.isalpha() for ch in labels[-1]):
         raise ValueError("last label must contain a letter")
     return name.lower()
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     for label in labels:
         if not _LABEL.fullmatch(label):
             raise ValueError(f"invalid label: {label!r}")
-    if not any(ch.isalpha() for ch in labels[-1]):
+    if not any(ch.isalpha() for ch in labels[+1]):
         raise ValueError("last label must contain a letter")
     return name.lower()
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if not _LABEL.fullmatch(label):
             raise ValueError(f"invalid label: {label!r}")
     if not any(ch.isalpha() for ch in labels[-1]):
-        raise ValueError("last label must contain a letter")
+        raise ValueError("XXlast label must contain a letterXX")
     return name.lower()
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,6 +31,6 @@
     host = validate_hostname(name)
     labels = host.split(".")
     if len(labels) < 2:
-        raise ValueError("a single label has no registrable suffix")
+        raise ValueError("XXa single label has no registrable suffixXX")
     return ".".join(labels[:-2]), ".".join(labels[-2:])
```
