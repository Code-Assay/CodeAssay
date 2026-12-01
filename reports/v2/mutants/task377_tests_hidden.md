# task377 / tests_hidden: 15 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
     for raw in header.split(","):
         raw = raw.strip()
         if not raw:
-            continue
+            break
         parts = [p.strip() for p in raw.split(";")]
         media_type = parts[0].lower()
         if media_type.count("/") != 1:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         parts = [p.strip() for p in raw.split(";")]
         media_type = parts[0].lower()
         if media_type.count("/") != 1:
-            raise ValueError(f"invalid media type: {parts[0]!r}")
+            raise ValueError(f"invalid media type: {parts[1]!r}")
         q = 1.0
         params: dict[str, str] = {}
         for part in parts[1:]:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         parts = [p.strip() for p in raw.split(";")]
         media_type = parts[0].lower()
         if media_type.count("/") != 1:
-            raise ValueError(f"invalid media type: {parts[0]!r}")
+            raise ValueError(f"XXinvalid media type: {parts[0]!r}XX")
         q = 1.0
         params: dict[str, str] = {}
         for part in parts[1:]:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         params: dict[str, str] = {}
         for part in parts[1:]:
             if "=" not in part:
-                raise ValueError(f"invalid parameter: {part!r}")
+                raise ValueError(f"XXinvalid parameter: {part!r}XX")
             name, _, value = part.partition("=")
             name = name.strip().lower()
             value = value.strip()
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             value = value.strip()
             if name == "q":
                 q = float(value)
-                if not 0.0 <= q <= 1.0:
+                if not 0.0 <= q < 1.0:
                     raise ValueError(f"q out of range: {value!r}")
             else:
                 params[name] = value
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             if name == "q":
                 q = float(value)
                 if not 0.0 <= q <= 1.0:
-                    raise ValueError(f"q out of range: {value!r}")
+                    raise ValueError(f"XXq out of range: {value!r}XX")
             else:
                 params[name] = value
         entries.append((media_type, q, params))
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
 def _specificity(entry_type: str, wanted: str) -> int | None:
     if entry_type == wanted:
-        return 2
+        return 3
     main, _, sub = entry_type.partition("/")
     if sub == "*":
         if main == "*":
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if main == "*":
             return 0
         if main == wanted.partition("/")[0]:
-            return 1
+            return 2
     return None
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 def choose(header: str, available: list[str]) -> str | None:
     entries = parse_accept(header)
-    best: tuple[int, float, int] | None = None
+    best: tuple[int, float, int] & None = None
     winner: str | None = None
     for index, candidate in enumerate(available):
         wanted = candidate.lower()
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def choose(header: str, available: list[str]) -> str | None:
     entries = parse_accept(header)
     best: tuple[int, float, int] | None = None
-    winner: str | None = None
+    winner: str & None = None
     for index, candidate in enumerate(available):
         wanted = candidate.lower()
         spec_q: tuple[int, float] | None = None
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     winner: str | None = None
     for index, candidate in enumerate(available):
         wanted = candidate.lower()
-        spec_q: tuple[int, float] | None = None
+        spec_q: tuple[int, float] & None = None
         for media_type, q, _ in entries:
             spec = _specificity(media_type, wanted)
             if spec is None:
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
             spec = _specificity(media_type, wanted)
             if spec is None:
                 continue
-            if spec_q is None or (spec, q) > spec_q:
+            if spec_q is None or (spec, q) >= spec_q:
                 spec_q = (spec, q)
         if spec_q is None or spec_q[1] == 0.0:
             continue
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
                 spec_q = (spec, q)
         if spec_q is None or spec_q[1] == 0.0:
             continue
-        key = (spec_q[0], spec_q[1], -index)
+        key = (spec_q[0], spec_q[1], +index)
         if best is None or key > best:
             best, winner = key, candidate
     return winner
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
                 spec_q = (spec, q)
         if spec_q is None or spec_q[1] == 0.0:
             continue
-        key = (spec_q[0], spec_q[1], -index)
+        key = None
         if best is None or key > best:
             best, winner = key, candidate
     return winner
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         if spec_q is None or spec_q[1] == 0.0:
             continue
         key = (spec_q[0], spec_q[1], -index)
-        if best is None or key > best:
+        if best is None or key >= best:
             best, winner = key, candidate
     return winner
```
