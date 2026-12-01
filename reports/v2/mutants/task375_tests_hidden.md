# task375 / tests_hidden: 14 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def parse_authorization(header: str | None) -> tuple[str, str]:
-    if not isinstance(header, str) or header == "":
+    if not isinstance(header, str) or header == "XXXX":
         raise ValueError("missing or empty Authorization header")
     if " " not in header:
         raise ValueError("Authorization header has no space")
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def parse_authorization(header: str | None) -> tuple[str, str]:
     if not isinstance(header, str) or header == "":
-        raise ValueError("missing or empty Authorization header")
+        raise ValueError("XXmissing or empty Authorization headerXX")
     if " " not in header:
         raise ValueError("Authorization header has no space")
     scheme, _, rest = header.partition(" ")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if not isinstance(header, str) or header == "":
         raise ValueError("missing or empty Authorization header")
     if " " not in header:
-        raise ValueError("Authorization header has no space")
+        raise ValueError("XXAuthorization header has no spaceXX")
     scheme, _, rest = header.partition(" ")
     credentials = rest.lstrip(" ")
     if scheme == "":
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if " " not in header:
         raise ValueError("Authorization header has no space")
     scheme, _, rest = header.partition(" ")
-    credentials = rest.lstrip(" ")
+    credentials = rest.lstrip("XX XX")
     if scheme == "":
         raise ValueError("empty scheme")
     if credentials == "":
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError("Authorization header has no space")
     scheme, _, rest = header.partition(" ")
     credentials = rest.lstrip(" ")
-    if scheme == "":
+    if scheme == "XXXX":
         raise ValueError("empty scheme")
     if credentials == "":
         raise ValueError("empty credentials")
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     scheme, _, rest = header.partition(" ")
     credentials = rest.lstrip(" ")
     if scheme == "":
-        raise ValueError("empty scheme")
+        raise ValueError("XXempty schemeXX")
     if credentials == "":
         raise ValueError("empty credentials")
     return scheme.lower(), credentials
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     credentials = rest.lstrip(" ")
     if scheme == "":
         raise ValueError("empty scheme")
-    if credentials == "":
+    if credentials == "XXXX":
         raise ValueError("empty credentials")
     return scheme.lower(), credentials
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if scheme == "":
         raise ValueError("empty scheme")
     if credentials == "":
-        raise ValueError("empty credentials")
+        raise ValueError("XXempty credentialsXX")
     return scheme.lower(), credentials
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 def extract_bearer(header: str | None) -> str:
     scheme, credentials = parse_authorization(header)
     if scheme != "bearer":
-        raise ValueError(f"expected bearer scheme, got {scheme!r}")
+        raise ValueError(f"XXexpected bearer scheme, got {scheme!r}XX")
     if not _TOKEN68.fullmatch(credentials):
         raise ValueError("token is not valid token68 text")
     return credentials
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     if scheme != "bearer":
         raise ValueError(f"expected bearer scheme, got {scheme!r}")
     if not _TOKEN68.fullmatch(credentials):
-        raise ValueError("token is not valid token68 text")
+        raise ValueError("XXtoken is not valid token68 textXX")
     return credentials
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 def parse_basic(header: str | None) -> tuple[str, str]:
     scheme, credentials = parse_authorization(header)
     if scheme != "basic":
-        raise ValueError(f"expected basic scheme, got {scheme!r}")
+        raise ValueError(f"XXexpected basic scheme, got {scheme!r}XX")
     try:
         raw = base64.b64decode(credentials, validate=True)
     except (binascii.Error, ValueError) as exc:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
     try:
         raw = base64.b64decode(credentials, validate=True)
     except (binascii.Error, ValueError) as exc:
-        raise ValueError("credentials are not valid base64") from exc
+        raise ValueError("XXcredentials are not valid base64XX") from exc
     try:
         text = raw.decode("utf-8")
     except UnicodeDecodeError as exc:
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     try:
         text = raw.decode("utf-8")
     except UnicodeDecodeError as exc:
-        raise ValueError("credentials are not valid UTF-8") from exc
+        raise ValueError("XXcredentials are not valid UTF-8XX") from exc
     if ":" not in text:
         raise ValueError("basic credentials have no colon")
     user, _, password = text.partition(":")
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     except UnicodeDecodeError as exc:
         raise ValueError("credentials are not valid UTF-8") from exc
     if ":" not in text:
-        raise ValueError("basic credentials have no colon")
+        raise ValueError("XXbasic credentials have no colonXX")
     user, _, password = text.partition(":")
     return user, password
```
