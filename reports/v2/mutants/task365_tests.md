# task365 / tests: 9 surviving mutants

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
