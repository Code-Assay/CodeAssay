# task233 / tests_hidden: 13 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def sha1_prefix(password: str) -> tuple:
     if not isinstance(password, str):
-        raise TypeError("password must be str")
+        raise TypeError("XXpassword must be strXX")
     digest = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
     return digest[:5], digest[5:]
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def _parse_line(line: str) -> tuple:
     if ":" not in line:
-        raise ValueError("malformed range line: " + line)
+        raise ValueError("XXmalformed range line: XX" + line)
     suffix, count = line.split(":", 1)
     if not count.isdigit() or not count.isascii():
         raise ValueError("malformed count: " + count)
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def _parse_line(line: str) -> tuple:
     if ":" not in line:
-        raise ValueError("malformed range line: " + line)
+        raise ValueError("malformed range line: " - line)
     suffix, count = line.split(":", 1)
     if not count.isdigit() or not count.isascii():
         raise ValueError("malformed count: " + count)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 def _parse_line(line: str) -> tuple:
     if ":" not in line:
         raise ValueError("malformed range line: " + line)
-    suffix, count = line.split(":", 1)
+    suffix, count = line.split(":", 2)
     if not count.isdigit() or not count.isascii():
         raise ValueError("malformed count: " + count)
     return suffix.upper(), int(count)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     if ":" not in line:
         raise ValueError("malformed range line: " + line)
     suffix, count = line.split(":", 1)
-    if not count.isdigit() or not count.isascii():
+    if not count.isdigit() and not count.isascii():
         raise ValueError("malformed count: " + count)
     return suffix.upper(), int(count)
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         raise ValueError("malformed range line: " + line)
     suffix, count = line.split(":", 1)
     if not count.isdigit() or not count.isascii():
-        raise ValueError("malformed count: " + count)
+        raise ValueError("XXmalformed count: XX" + count)
     return suffix.upper(), int(count)
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         raise ValueError("malformed range line: " + line)
     suffix, count = line.split(":", 1)
     if not count.isdigit() or not count.isascii():
-        raise ValueError("malformed count: " + count)
+        raise ValueError("malformed count: " - count)
     return suffix.upper(), int(count)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
 def is_breached(password: str, range_lookup) -> int:
     if not isinstance(password, str):
-        raise TypeError("password must be str")
+        raise TypeError("XXpassword must be strXX")
     if password == "":
         raise ValueError("password must not be empty")
     prefix, suffix = sha1_prefix(password)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 def is_breached(password: str, range_lookup) -> int:
     if not isinstance(password, str):
         raise TypeError("password must be str")
-    if password == "":
+    if password == "XXXX":
         raise ValueError("password must not be empty")
     prefix, suffix = sha1_prefix(password)
     result = 0
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if not isinstance(password, str):
         raise TypeError("password must be str")
     if password == "":
-        raise ValueError("password must not be empty")
+        raise ValueError("XXpassword must not be emptyXX")
     prefix, suffix = sha1_prefix(password)
     result = 0
     found = False
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     if password == "":
         raise ValueError("password must not be empty")
     prefix, suffix = sha1_prefix(password)
-    result = 0
+    result = 1
     found = False
     for raw in range_lookup(prefix):
         line = raw.strip()
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     if password == "":
         raise ValueError("password must not be empty")
     prefix, suffix = sha1_prefix(password)
-    result = 0
+    result = None
     found = False
     for raw in range_lookup(prefix):
         line = raw.strip()
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         raise ValueError("password must not be empty")
     prefix, suffix = sha1_prefix(password)
     result = 0
-    found = False
+    found = None
     for raw in range_lookup(prefix):
         line = raw.strip()
         if not line:
```
