# task376 / tests_hidden: 6 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _split(text: str) -> tuple[str | None, str | None, str, str | None, str | None]:
     if not isinstance(text, str):
-        raise TypeError("expected a str")
+        raise TypeError("XXexpected a strXX")
     match = _URI.match(text)
     scheme, authority, path, query, fragment = match.groups()
     return scheme, authority, path, query, fragment
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
             if out:
                 out.pop()
         elif path in (".", ".."):
-            path = ""
+            path = None
         else:
             end = path.find("/", 1)
             if end < 0:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         elif path in (".", ".."):
             path = ""
         else:
-            end = path.find("/", 1)
+            end = path.find("/", 2)
             if end < 0:
                 end = len(path)
             out.append(path[:end])
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             path = ""
         else:
             end = path.find("/", 1)
-            if end < 0:
+            if end <= 0:
                 end = len(path)
             out.append(path[:end])
             path = path[end:]
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             path = ""
         else:
             end = path.find("/", 1)
-            if end < 0:
+            if end < 1:
                 end = len(path)
             out.append(path[:end])
             path = path[end:]
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     b_scheme, b_auth, b_path, b_query, _ = _split(base)
     r_scheme, r_auth, r_path, r_query, r_frag = _split(reference)
     if b_scheme is None:
-        raise ValueError("base URI must have a scheme")
+        raise ValueError("XXbase URI must have a schemeXX")
     if r_scheme is not None:
         scheme, auth, path, query = r_scheme, r_auth, _remove_dot_segments(r_path), r_query
     elif r_auth is not None:
```
