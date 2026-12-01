# task365 / tests_hidden: 31 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 def _parse_value(raw: str, line_no: int) -> str:
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"'):
+        if len(raw) <= 2 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 def _parse_value(raw: str, line_no: int) -> str:
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"'):
+        if len(raw) < 3 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 def _parse_value(raw: str, line_no: int) -> str:
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"'):
+        if len(raw) < 2 and not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     raw = raw.strip()
     if raw.startswith('"'):
         if len(raw) < 2 or not raw.endswith('"'):
-            raise ValueError(f"line {line_no}: unterminated double quote")
+            raise ValueError(f"XXline {line_no}: unterminated double quoteXX")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     if raw.startswith('"'):
         if len(raw) < 2 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
-        return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
+        return raw[1:-1].replace('XX\\"XX', '"').replace("\\n", "\n")
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     if raw.startswith('"'):
         if len(raw) < 2 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
-        return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
+        return raw[1:-1].replace('\\"', 'XX"XX').replace("\\n", "\n")
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     if raw.startswith('"'):
         if len(raw) < 2 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
-        return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
+        return raw[1:-1].replace('\\"', '"').replace("XX\\nXX", "\n")
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     if raw.startswith('"'):
         if len(raw) < 2 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
-        return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
+        return raw[1:-1].replace('\\"', '"').replace("\\n", "XX\nXX")
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         if len(raw) < 2 or not raw.endswith('"'):
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
-    if raw.startswith("'"):
+    if raw.startswith("XX'XX"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) <= 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) < 3 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) < 2 or  raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) < 2 or not raw.endswith("XX'XX"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
             raise ValueError(f"line {line_no}: unterminated double quote")
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) < 2 and not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
-            raise ValueError(f"line {line_no}: unterminated single quote")
+            raise ValueError(f"XXline {line_no}: unterminated single quoteXX")
         return raw[1:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
-        return raw[1:-1]
+        return raw[2:-1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
-        return raw[1:-1]
+        return raw[1:+1]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
-        return raw[1:-1]
+        return raw[1:-2]
     return raw.split(" #", 1)[0].rstrip()
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
-    return raw.split(" #", 1)[0].rstrip()
+    return raw.split(" #", 2)[0].rstrip()
 
 
 def load_secrets(text: str, required: list, allowed_prefixes: tuple = ("APP_",)) -> dict:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 
 def load_secrets(text: str, required: list, allowed_prefixes: tuple = ("APP_",)) -> dict:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     config: dict = {}
     for line_no, line in enumerate(text.splitlines(), start=1):
         stripped = line.strip()
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     if not isinstance(text, str):
         raise TypeError("text must be a str")
     config: dict = {}
-    for line_no, line in enumerate(text.splitlines(), start=1):
+    for line_no, line in enumerate(text.splitlines(), start=2):
         stripped = line.strip()
         if not stripped or stripped.startswith("#"):
             continue
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     config: dict = {}
     for line_no, line in enumerate(text.splitlines(), start=1):
         stripped = line.strip()
-        if not stripped or stripped.startswith("#"):
+        if not stripped or stripped.startswith("XX#XX"):
             continue
         if stripped.startswith("export "):
             stripped = stripped[len("export "):].lstrip()
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     config: dict = {}
     for line_no, line in enumerate(text.splitlines(), start=1):
         stripped = line.strip()
-        if not stripped or stripped.startswith("#"):
+        if not stripped and stripped.startswith("#"):
             continue
         if stripped.startswith("export "):
             stripped = stripped[len("export "):].lstrip()
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     for line_no, line in enumerate(text.splitlines(), start=1):
         stripped = line.strip()
         if not stripped or stripped.startswith("#"):
-            continue
+            break
         if stripped.startswith("export "):
             stripped = stripped[len("export "):].lstrip()
         key, sep, raw = stripped.partition("=")
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
         stripped = line.strip()
         if not stripped or stripped.startswith("#"):
             continue
-        if stripped.startswith("export "):
+        if stripped.startswith("XXexport XX"):
             stripped = stripped[len("export "):].lstrip()
         key, sep, raw = stripped.partition("=")
         key = key.strip()
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         if not stripped or stripped.startswith("#"):
             continue
         if stripped.startswith("export "):
-            stripped = stripped[len("export "):].lstrip()
+            stripped = stripped[len("XXexport XX"):].lstrip()
         key, sep, raw = stripped.partition("=")
         key = key.strip()
         if not sep or not _KEY.match(key):
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         if not stripped or stripped.startswith("#"):
             continue
         if stripped.startswith("export "):
-            stripped = stripped[len("export "):].lstrip()
+            stripped = None
         key, sep, raw = stripped.partition("=")
         key = key.strip()
         if not sep or not _KEY.match(key):
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
             stripped = stripped[len("export "):].lstrip()
         key, sep, raw = stripped.partition("=")
         key = key.strip()
-        if not sep or not _KEY.match(key):
+        if not sep and not _KEY.match(key):
             raise ValueError(f"line {line_no}: expected KEY=VALUE")
         value = _parse_value(raw, line_no)
         if any(key.startswith(prefix) for prefix in allowed_prefixes):
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         key, sep, raw = stripped.partition("=")
         key = key.strip()
         if not sep or not _KEY.match(key):
-            raise ValueError(f"line {line_no}: expected KEY=VALUE")
+            raise ValueError(f"XXline {line_no}: expected KEY=VALUEXX")
         value = _parse_value(raw, line_no)
         if any(key.startswith(prefix) for prefix in allowed_prefixes):
             config[key] = value
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,5 +44,5 @@
 
 
 def redact(config: dict) -> dict:
-    return {key: (value[:2] + "***" if len(value) >= 3 else "***") for key, value in config.items()}
+    return {key: (value[:2] + "***" if len(value) > 3 else "***") for key, value in config.items()}
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,5 +44,5 @@
 
 
 def redact(config: dict) -> dict:
-    return {key: (value[:2] + "***" if len(value) >= 3 else "***") for key, value in config.items()}
+    return {key: (value[:2] + "***" if len(value) >= 4 else "***") for key, value in config.items()}
```
