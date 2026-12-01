# task384 / tests: 11 surviving mutants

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
