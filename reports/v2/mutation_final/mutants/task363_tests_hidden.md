# task363 / tests_hidden: 4 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _encode(token) -> bytes:
     if not isinstance(token, str):
-        raise TypeError("token must be a str")
+        raise TypeError("XXtoken must be a strXX")
     if not token:
         raise ValueError("token must not be empty")
     return unicodedata.normalize("NFC", token).encode("utf-8")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if not isinstance(token, str):
         raise TypeError("token must be a str")
     if not token:
-        raise ValueError("token must not be empty")
+        raise ValueError("XXtoken must not be emptyXX")
     return unicodedata.normalize("NFC", token).encode("utf-8")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def compare_tokens(a: str, b: str) -> bool:
-    if not isinstance(a, str) or not isinstance(b, str):
+    if not isinstance(a, str) and not isinstance(b, str):
         raise TypeError("tokens must be str")
     return hmac.compare_digest(unicodedata.normalize("NFC", a).encode("utf-8"),
                                unicodedata.normalize("NFC", b).encode("utf-8"))
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def compare_tokens(a: str, b: str) -> bool:
     if not isinstance(a, str) or not isinstance(b, str):
-        raise TypeError("tokens must be str")
+        raise TypeError("XXtokens must be strXX")
     return hmac.compare_digest(unicodedata.normalize("NFC", a).encode("utf-8"),
                                unicodedata.normalize("NFC", b).encode("utf-8"))
```
