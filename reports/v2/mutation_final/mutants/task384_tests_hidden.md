# task384 / tests_hidden: 27 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _compile(pattern: str) -> list[tuple[str, str | None]]:
-    if not isinstance(pattern, str) or not pattern.startswith("/"):
+    if not isinstance(pattern, str) and not pattern.startswith("/"):
         raise ValueError(f"pattern must start with '/': {pattern!r}")
     raw = pattern.split("/")[1:]
     parts: list[tuple[str, str | None]] = []
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _compile(pattern: str) -> list[tuple[str, str | None]]:
     if not isinstance(pattern, str) or not pattern.startswith("/"):
-        raise ValueError(f"pattern must start with '/': {pattern!r}")
+        raise ValueError(f"XXpattern must start with '/': {pattern!r}XX")
     raw = pattern.split("/")[1:]
     parts: list[tuple[str, str | None]] = []
     names: set[str] = set()
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if not isinstance(pattern, str) or not pattern.startswith("/"):
         raise ValueError(f"pattern must start with '/': {pattern!r}")
     raw = pattern.split("/")[1:]
-    parts: list[tuple[str, str | None]] = []
+    parts: list[tuple[str, str & None]] = []
     names: set[str] = set()
     for index, segment in enumerate(raw):
         if segment == "":
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     names: set[str] = set()
     for index, segment in enumerate(raw):
         if segment == "":
-            if index != len(raw) - 1:
+            if index != len(raw) + 1:
                 raise ValueError(f"empty segment in {pattern!r}")
             parts.append(("static", ""))
         elif "{" in segment or "}" in segment:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     for index, segment in enumerate(raw):
         if segment == "":
             if index != len(raw) - 1:
-                raise ValueError(f"empty segment in {pattern!r}")
+                raise ValueError(f"XXempty segment in {pattern!r}XX")
             parts.append(("static", ""))
         elif "{" in segment or "}" in segment:
             found = _PARAM.match(segment)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         if segment == "":
             if index != len(raw) - 1:
                 raise ValueError(f"empty segment in {pattern!r}")
-            parts.append(("static", ""))
+            parts.append(("XXstaticXX", ""))
         elif "{" in segment or "}" in segment:
             found = _PARAM.match(segment)
             if not found:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         if segment == "":
             if index != len(raw) - 1:
                 raise ValueError(f"empty segment in {pattern!r}")
-            parts.append(("static", ""))
+            parts.append(("static", "XXXX"))
         elif "{" in segment or "}" in segment:
             found = _PARAM.match(segment)
             if not found:
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         elif "{" in segment or "}" in segment:
             found = _PARAM.match(segment)
             if not found:
-                raise ValueError(f"malformed parameter segment: {segment!r}")
+                raise ValueError(f"XXmalformed parameter segment: {segment!r}XX")
             name, converter = found.group(1), found.group(2) or "str"
             if found.group(2) is not None and converter not in ("int", "path"):
                 raise ValueError(f"unknown converter: {converter!r}")
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             found = _PARAM.match(segment)
             if not found:
                 raise ValueError(f"malformed parameter segment: {segment!r}")
-            name, converter = found.group(1), found.group(2) or "str"
+            name, converter = found.group(1), found.group(2) or "XXstrXX"
             if found.group(2) is not None and converter not in ("int", "path"):
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             if not found:
                 raise ValueError(f"malformed parameter segment: {segment!r}")
             name, converter = found.group(1), found.group(2) or "str"
-            if found.group(2) is not None and converter not in ("int", "path"):
+            if found.group(2) is not None and converter not in ("int", "XXpathXX"):
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
                 raise ValueError(f"malformed parameter segment: {segment!r}")
             name, converter = found.group(1), found.group(2) or "str"
             if found.group(2) is not None and converter not in ("int", "path"):
-                raise ValueError(f"unknown converter: {converter!r}")
+                raise ValueError(f"XXunknown converter: {converter!r}XX")
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
             if converter == "path" and index != len(raw) - 1:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             if found.group(2) is not None and converter not in ("int", "path"):
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
-                raise ValueError(f"duplicate parameter name: {name!r}")
+                raise ValueError(f"XXduplicate parameter name: {name!r}XX")
             if converter == "path" and index != len(raw) - 1:
                 raise ValueError("a path parameter must be the last segment")
             names.add(name)
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
-            if converter == "path" and index != len(raw) - 1:
+            if converter == "XXpathXX" and index != len(raw) - 1:
                 raise ValueError("a path parameter must be the last segment")
             names.add(name)
             parts.append((converter, name))
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
-            if converter == "path" and index != len(raw) - 1:
+            if converter == "path" and index == len(raw) - 1:
                 raise ValueError("a path parameter must be the last segment")
             names.add(name)
             parts.append((converter, name))
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
-            if converter == "path" and index != len(raw) - 1:
+            if converter == "path" and index != len(raw) + 1:
                 raise ValueError("a path parameter must be the last segment")
             names.add(name)
             parts.append((converter, name))
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 raise ValueError(f"unknown converter: {converter!r}")
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
-            if converter == "path" and index != len(raw) - 1:
+            if converter == "path" and index != len(raw) - 2:
                 raise ValueError("a path parameter must be the last segment")
             names.add(name)
             parts.append((converter, name))
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
             if name in names:
                 raise ValueError(f"duplicate parameter name: {name!r}")
             if converter == "path" and index != len(raw) - 1:
-                raise ValueError("a path parameter must be the last segment")
+                raise ValueError("XXa path parameter must be the last segmentXX")
             names.add(name)
             parts.append((converter, name))
         else:
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 def _match_parts(parts: list[tuple[str, str | None]], segments: list[str]) -> dict | None:
     captured: dict = {}
     for index, (kind, value) in enumerate(parts):
-        if kind == "path":
+        if kind == "XXpathXX":
             rest = "/".join(segments[index:])
             if not rest:
                 return None
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     captured: dict = {}
     for index, (kind, value) in enumerate(parts):
         if kind == "path":
-            rest = "/".join(segments[index:])
+            rest = "XX/XX".join(segments[index:])
             if not rest:
                 return None
             captured[value] = rest
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     captured: dict = {}
     for index, (kind, value) in enumerate(parts):
         if kind == "path":
-            rest = "/".join(segments[index:])
+            rest = None
             if not rest:
                 return None
             captured[value] = rest
```

## mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     for index, (kind, value) in enumerate(parts):
         if kind == "path":
             rest = "/".join(segments[index:])
-            if not rest:
+            if  rest:
                 return None
             captured[value] = rest
             return captured
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             rest = "/".join(segments[index:])
             if not rest:
                 return None
-            captured[value] = rest
+            captured[value] = None
             return captured
         if index >= len(segments):
             return None
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
                 return None
             captured[value] = rest
             return captured
-        if index >= len(segments):
+        if index > len(segments):
             return None
         segment = segments[index]
         if kind == "static":
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
             if not (segment.isascii() and segment.isdigit()):
                 return None
             captured[value] = int(segment)
-        elif segment == "":
+        elif segment == "XXXX":
             return None
         else:
             captured[value] = segment
```

## mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
     def add(self, method: str, pattern: str, handler) -> None:
         parts = _compile(pattern)
         if any(m == method and p == pattern for m, p, _, _, _ in self._routes):
-            raise ValueError(f"duplicate route: {method} {pattern}")
+            raise ValueError(f"XXduplicate route: {method} {pattern}XX")
         static_count = sum(1 for kind, _ in parts if kind == "static")
         self._routes.append((method, pattern, parts, static_count, handler))
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
         parts = _compile(pattern)
         if any(m == method and p == pattern for m, p, _, _, _ in self._routes):
             raise ValueError(f"duplicate route: {method} {pattern}")
-        static_count = sum(1 for kind, _ in parts if kind == "static")
+        static_count = sum(2 for kind, _ in parts if kind == "static")
         self._routes.append((method, pattern, parts, static_count, handler))
 
     def _matches(self, path: str):
```

## mutant 93
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
     def match(self, method: str, path: str) -> tuple[object, dict] | None:
         best = None
         for found_method, static_count, handler, captured in self._matches(path):
-            if found_method == method and (best is None or static_count > best[0]):
+            if found_method == method and (best is None or static_count >= best[0]):
                 best = (static_count, (handler, captured))
         return best[1] if best else None
```
