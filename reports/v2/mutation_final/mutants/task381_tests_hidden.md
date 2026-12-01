# task381 / tests_hidden: 12 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _check_strings(items, what: str) -> None:
     if not isinstance(items, list) or not all(isinstance(i, str) and i for i in items):
-        raise ValueError(f"{what} must be a list of non-empty strings")
+        raise ValueError(f"XX{what} must be a list of non-empty stringsXX")
 
 
 class CorsPolicy:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         allow_credentials: bool = False,
         max_age: int = 600,
     ) -> None:
-        _check_strings(allowed_origins, "allowed_origins")
+        _check_strings(allowed_origins, "XXallowed_originsXX")
         _check_strings(allowed_methods, "allowed_methods")
         _check_strings(allowed_headers, "allowed_headers")
         for pattern in allowed_origins:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         max_age: int = 600,
     ) -> None:
         _check_strings(allowed_origins, "allowed_origins")
-        _check_strings(allowed_methods, "allowed_methods")
+        _check_strings(allowed_methods, "XXallowed_methodsXX")
         _check_strings(allowed_headers, "allowed_headers")
         for pattern in allowed_origins:
             if pattern == "*":
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     ) -> None:
         _check_strings(allowed_origins, "allowed_origins")
         _check_strings(allowed_methods, "allowed_methods")
-        _check_strings(allowed_headers, "allowed_headers")
+        _check_strings(allowed_headers, "XXallowed_headersXX")
         for pattern in allowed_origins:
             if pattern == "*":
                 if allow_credentials:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         for pattern in allowed_origins:
             if pattern == "*":
                 if allow_credentials:
-                    raise ValueError("'*' cannot be combined with credentials")
+                    raise ValueError("XX'*' cannot be combined with credentialsXX")
             elif not _PATTERN.fullmatch(pattern):
                 raise ValueError(f"invalid origin pattern: {pattern!r}")
         if isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
                 if allow_credentials:
                     raise ValueError("'*' cannot be combined with credentials")
             elif not _PATTERN.fullmatch(pattern):
-                raise ValueError(f"invalid origin pattern: {pattern!r}")
+                raise ValueError(f"XXinvalid origin pattern: {pattern!r}XX")
         if isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0:
             raise ValueError("max_age must be a non-negative int")
         self.allowed_origins = list(allowed_origins)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
                     raise ValueError("'*' cannot be combined with credentials")
             elif not _PATTERN.fullmatch(pattern):
                 raise ValueError(f"invalid origin pattern: {pattern!r}")
-        if isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0:
+        if isinstance(max_age, bool) and not isinstance(max_age, int) or max_age < 0:
             raise ValueError("max_age must be a non-negative int")
         self.allowed_origins = list(allowed_origins)
         self.allowed_methods = list(allowed_methods)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
             elif not _PATTERN.fullmatch(pattern):
                 raise ValueError(f"invalid origin pattern: {pattern!r}")
         if isinstance(max_age, bool) or not isinstance(max_age, int) or max_age < 0:
-            raise ValueError("max_age must be a non-negative int")
+            raise ValueError("XXmax_age must be a non-negative intXX")
         self.allowed_origins = list(allowed_origins)
         self.allowed_methods = list(allowed_methods)
         self.allowed_headers = {h.lower() for h in allowed_headers}
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
 
     def _match(self, origin: str) -> str | None:
         for pattern in self.allowed_origins:
-            if pattern == "*" or pattern == origin:
+            if pattern == "XX*XX" or pattern == origin:
                 return pattern
             if "*" in pattern:
                 prefix, suffix = pattern.split("*", 1)
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             if pattern == "*" or pattern == origin:
                 return pattern
             if "*" in pattern:
-                prefix, suffix = pattern.split("*", 1)
+                prefix, suffix = pattern.split("*", 2)
                 middle = origin[len(prefix):len(origin) - len(suffix)]
                 if origin.startswith(prefix) and origin.endswith(suffix) and middle:
                     return pattern
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
                 return pattern
             if "*" in pattern:
                 prefix, suffix = pattern.split("*", 1)
-                middle = origin[len(prefix):len(origin) - len(suffix)]
+                middle = origin[len(prefix):len(origin) + len(suffix)]
                 if origin.startswith(prefix) and origin.endswith(suffix) and middle:
                     return pattern
         return None
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
         headers = {
             "Access-Control-Allow-Origin": base["Access-Control-Allow-Origin"],
             "Access-Control-Allow-Methods": ", ".join(self.allowed_methods),
-            "Access-Control-Allow-Headers": ", ".join(request_headers),
+            "Access-Control-Allow-Headers": "XX, XX".join(request_headers),
             "Access-Control-Max-Age": str(self.max_age),
         }
         headers.update({k: v for k, v in base.items() if k not in headers})
```
