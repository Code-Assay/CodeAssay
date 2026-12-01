# task275 / tests: 36 surviving mutants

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

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     if raw in ("true", "false"):
         return raw == "true"
     if _INT.match(raw):
-        return int(raw.replace("_", ""))
+        return int(raw.replace("XX_XX", ""))
     if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
         return float(raw.replace("_", ""))
     raise TomlError(f"line {n}: unrecognized value {raw!r}")
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         return raw == "true"
     if _INT.match(raw):
         return int(raw.replace("_", ""))
-    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
+    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "XXEXX" in raw):
         return float(raw.replace("_", ""))
     raise TomlError(f"line {n}: unrecognized value {raw!r}")
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         return raw == "true"
     if _INT.match(raw):
         return int(raw.replace("_", ""))
-    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
+    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" not in raw):
         return float(raw.replace("_", ""))
     raise TomlError(f"line {n}: unrecognized value {raw!r}")
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if _INT.match(raw):
         return int(raw.replace("_", ""))
     if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
-        return float(raw.replace("_", ""))
+        return float(raw.replace("XX_XX", ""))
     raise TomlError(f"line {n}: unrecognized value {raw!r}")
```

## mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if _INT.match(raw):
         return int(raw.replace("_", ""))
     if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
-        return float(raw.replace("_", ""))
+        return float(raw.replace("_", "XXXX"))
     raise TomlError(f"line {n}: unrecognized value {raw!r}")
```

## mutant 81
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         return int(raw.replace("_", ""))
     if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
         return float(raw.replace("_", ""))
-    raise TomlError(f"line {n}: unrecognized value {raw!r}")
+    raise TomlError(f"XXline {n}: unrecognized value {raw!r}XX")
 
 
 def _split_items(body: str, n: int) -> list:
```

## mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 
 def _split_items(body: str, n: int) -> list:
     """Split an array body on commas that are outside strings."""
-    items, current, quote, escaped = [], [], None, False
+    items, current, quote, escaped = [], [], None, True
     for ch in body:
         if quote:
             current.append(ch)
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         if quote:
             current.append(ch)
             if escaped:
-                escaped = False
+                escaped = None
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## mutant 94
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
-                quote = None
+                quote = ""
         elif ch in "\"'":
             quote = ch
             current.append(ch)
```

## mutant 96
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
                 escaped = True
             elif ch == quote:
                 quote = None
-        elif ch in "\"'":
+        elif ch in "XX\"'XX":
             quote = ch
             current.append(ch)
         elif ch == ",":
```

## mutant 102
```diff
--- src/solution.py
+++ src/solution.py
@@ -68,7 +68,7 @@
         else:
             current.append(ch)
     if quote:
-        raise TomlError(f"line {n}: unterminated string")
+        raise TomlError(f"XXline {n}: unterminated stringXX")
     items.append("".join(current))
     return [s.strip() for s in items]
```

## mutant 104
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
 
 def _closes_array(raw: str) -> bool:
     """True when a ']' appears outside every string in raw."""
-    quote, escaped = None, False
+    quote, escaped = None, True
     for ch in raw:
         if quote:
             if escaped:
```

## mutant 107
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
     for ch in raw:
         if quote:
             if escaped:
-                escaped = False
+                escaped = None
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## mutant 109
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "XX\\XX" and quote == '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 110
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "\\" and quote != '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 111
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "\\" and quote == 'XX"XX':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## mutant 113
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
             if escaped:
                 escaped = False
             elif ch == "\\" and quote == '"':
-                escaped = True
+                escaped = False
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
```

## mutant 114
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
             if escaped:
                 escaped = False
             elif ch == "\\" and quote == '"':
-                escaped = True
+                escaped = None
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
```

## mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -83,7 +83,7 @@
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
-                quote = None
+                quote = ""
         elif ch in "\"'":
             quote = ch
         elif ch == "]":
```

## mutant 118
```diff
--- src/solution.py
+++ src/solution.py
@@ -84,7 +84,7 @@
                 escaped = True
             elif ch == quote:
                 quote = None
-        elif ch in "\"'":
+        elif ch in "XX\"'XX":
             quote = ch
         elif ch == "]":
             return True
```

## mutant 131
```diff
--- src/solution.py
+++ src/solution.py
@@ -93,7 +93,7 @@
 
 def _array(raw: str, n: int) -> list:
     items = _split_items(raw.strip()[1:-1], n)
-    if items and items[-1] == "":
+    if items and items[-1] == "XXXX":
         items.pop()
     values = [_scalar(item, n) for item in items if item != ""]
     kinds = {type(v) for v in values}
```

## mutant 134
```diff
--- src/solution.py
+++ src/solution.py
@@ -95,7 +95,7 @@
     items = _split_items(raw.strip()[1:-1], n)
     if items and items[-1] == "":
         items.pop()
-    values = [_scalar(item, n) for item in items if item != ""]
+    values = [_scalar(item, n) for item in items if item != "XXXX"]
     kinds = {type(v) for v in values}
     if len(kinds) > 1:
         raise TomlError(f"line {n}: mixed types in array")
```

## mutant 139
```diff
--- src/solution.py
+++ src/solution.py
@@ -98,7 +98,7 @@
     values = [_scalar(item, n) for item in items if item != ""]
     kinds = {type(v) for v in values}
     if len(kinds) > 1:
-        raise TomlError(f"line {n}: mixed types in array")
+        raise TomlError(f"XXline {n}: mixed types in arrayXX")
     return values
```

## mutant 146
```diff
--- src/solution.py
+++ src/solution.py
@@ -107,7 +107,7 @@
     for part in parts[:-1]:
         table = table.setdefault(part, {})
         if not isinstance(table, dict):
-            raise TomlError(f"line {n}: key {part!r} is not a table")
+            raise TomlError(f"XXline {n}: key {part!r} is not a tableXX")
     if parts[-1] in table:
         raise TomlError(f"line {n}: duplicate key {parts[-1]!r}")
     table[parts[-1]] = value
```

## mutant 152
```diff
--- src/solution.py
+++ src/solution.py
@@ -109,7 +109,7 @@
         if not isinstance(table, dict):
             raise TomlError(f"line {n}: key {part!r} is not a table")
     if parts[-1] in table:
-        raise TomlError(f"line {n}: duplicate key {parts[-1]!r}")
+        raise TomlError(f"XXline {n}: duplicate key {parts[-1]!r}XX")
     table[parts[-1]] = value
```

## mutant 182
```diff
--- src/solution.py
+++ src/solution.py
@@ -128,7 +128,7 @@
         if line.startswith("["):
             name = line[1:-1].strip() if line.endswith("]") else None
             if not name or not _KEY.match(name):
-                raise TomlError(f"line {n}: bad table header")
+                raise TomlError(f"XXline {n}: bad table headerXX")
             if name in seen_tables:
                 raise TomlError(f"line {n}: table {name!r} defined twice")
             seen_tables.add(name)
```

## mutant 184
```diff
--- src/solution.py
+++ src/solution.py
@@ -130,7 +130,7 @@
             if not name or not _KEY.match(name):
                 raise TomlError(f"line {n}: bad table header")
             if name in seen_tables:
-                raise TomlError(f"line {n}: table {name!r} defined twice")
+                raise TomlError(f"XXline {n}: table {name!r} defined twiceXX")
             seen_tables.add(name)
             current = root
             for part in name.split("."):
```

## mutant 198
```diff
--- src/solution.py
+++ src/solution.py
@@ -140,7 +140,7 @@
         key, sep, raw = line.partition("=")
         key = key.strip()
         if not sep or not _KEY.match(key):
-            raise TomlError(f"line {n}: expected 'key = value'")
+            raise TomlError(f"XXline {n}: expected 'key = value'XX")
         raw = raw.strip()
         if raw.startswith("["):
             start = n
```

## mutant 207
```diff
--- src/solution.py
+++ src/solution.py
@@ -147,7 +147,7 @@
             while not _closes_array(raw):
                 i += 1
                 if i >= len(lines):
-                    raise TomlError(f"line {start}: unterminated array")
+                    raise TomlError(f"XXline {start}: unterminated arrayXX")
                 raw += " " + _strip_comment(lines[i]).strip()
             value = _array(raw, start)
         else:
```
