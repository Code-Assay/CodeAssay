# task275 / tests_hidden: 89 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 
 def _strip_comment(line: str) -> str:
-    quote = None
+    quote = ""
     escaped = False
     for i, ch in enumerate(line):
         if quote:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 def _strip_comment(line: str) -> str:
     quote = None
-    escaped = False
+    escaped = True
     for i, ch in enumerate(line):
         if quote:
             if escaped:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 def _strip_comment(line: str) -> str:
     quote = None
-    escaped = False
+    escaped = None
     for i, ch in enumerate(line):
         if quote:
             if escaped:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     for i, ch in enumerate(line):
         if quote:
             if escaped:
-                escaped = False
+                escaped = True
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     for i, ch in enumerate(line):
         if quote:
             if escaped:
-                escaped = False
+                escaped = None
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch != "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "XX\\XX" and quote == '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "\\" and quote != '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "\\" and quote == 'XX"XX':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "\\" or quote == '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             if escaped:
                 escaped = False
             elif ch == "\\" and quote == '"':
-                escaped = True
+                escaped = False
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             if escaped:
                 escaped = False
             elif ch == "\\" and quote == '"':
-                escaped = True
+                escaped = None
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
                 escaped = False
             elif ch == "\\" and quote == '"':
                 escaped = True
-            elif ch == quote:
+            elif ch != quote:
                 quote = None
         elif ch in "\"'":
             quote = ch
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
-                quote = None
+                quote = ""
         elif ch in "\"'":
             quote = ch
         elif ch == "#":
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
                 escaped = True
             elif ch == quote:
                 quote = None
-        elif ch in "\"'":
+        elif ch in "XX\"'XX":
             quote = ch
         elif ch == "#":
             return line[:i]
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
-            quote = ch
+            quote = None
         elif ch == "#":
             return line[:i]
     return line
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 def _scalar(raw: str, n: int):
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
+        if len(raw) <= 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 def _scalar(raw: str, n: int):
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
+        if len(raw) < 3 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 def _scalar(raw: str, n: int):
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
+        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('XX\\"XX') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 def _scalar(raw: str, n: int):
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
+        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and  raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 def _scalar(raw: str, n: int):
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
+        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('XX\\\\"XX'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
 def _scalar(raw: str, n: int):
     raw = raw.strip()
     if raw.startswith('"'):
-        if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
+        if len(raw) < 2 and not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
     raw = raw.strip()
     if raw.startswith('"'):
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
-            raise TomlError(f"line {n}: unterminated string")
+            raise TomlError(f"XXline {n}: unterminated stringXX")
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"XX\\(.)XX", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"XXnXX": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "XX\nXX", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "XXtXX": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "XX\tXX", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", 'XX"XX': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': 'XX"XX', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "XX\\XX": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "XX\\XX"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(2), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(1)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         if len(raw) < 2 or not raw.endswith('"') or raw.endswith('\\"') and not raw.endswith('\\\\"'):
             raise TomlError(f"line {n}: unterminated string")
         body = raw[1:-1]
-        return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
+        return re.sub(r"\\(.)", lambda m: None, body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) <= 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
         return raw[1:-1]
     if raw in ("true", "false"):
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) < 3 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
         return raw[1:-1]
     if raw in ("true", "false"):
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         body = raw[1:-1]
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
-        if len(raw) < 2 or not raw.endswith("'"):
+        if len(raw) < 2 and not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
         return raw[1:-1]
     if raw in ("true", "false"):
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(m.group(1), m.group(0)), body)
     if raw.startswith("'"):
         if len(raw) < 2 or not raw.endswith("'"):
-            raise TomlError(f"line {n}: unterminated string")
+            raise TomlError(f"XXline {n}: unterminated stringXX")
         return raw[1:-1]
     if raw in ("true", "false"):
         return raw == "true"
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         if len(raw) < 2 or not raw.endswith("'"):
             raise TomlError(f"line {n}: unterminated string")
         return raw[1:-1]
-    if raw in ("true", "false"):
+    if raw in ("XXtrueXX", "false"):
         return raw == "true"
     if _INT.match(raw):
         return int(raw.replace("_", ""))
```
