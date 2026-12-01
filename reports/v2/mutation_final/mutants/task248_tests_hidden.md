# task248 / tests_hidden: 19 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
+_UNRESERVED = set("XXABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~XX")
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-_UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
+_UNRESERVED = None
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
-_SUB_DELIMS = set("!$&'()*+,;=")
+_SUB_DELIMS = set("XX!$&'()*+,;=XX")
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
     "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
-_SUB_DELIMS = set("!$&'()*+,;=")
+_SUB_DELIMS = None
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
     "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 _UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
-    "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
+    "path": _UNRESERVED | _SUB_DELIMS & set(":@"),
     "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
     "form": _UNRESERVED - {"~"},
 }
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 _UNRESERVED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
-    "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
+    "path": _UNRESERVED | _SUB_DELIMS | set("XX:@XX"),
     "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
     "form": _UNRESERVED - {"~"},
 }
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
-    "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
+    "query": _UNRESERVED | (_SUB_DELIMS + set("&+=")) | set(":@/?"),
     "form": _UNRESERVED - {"~"},
 }
 _HEX = "0123456789abcdefABCDEF"
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
-    "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
+    "query": _UNRESERVED | (_SUB_DELIMS - set("XX&+=XX")) | set(":@/?"),
     "form": _UNRESERVED - {"~"},
 }
 _HEX = "0123456789abcdefABCDEF"
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 _SUB_DELIMS = set("!$&'()*+,;=")
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
-    "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
+    "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set("XX:@/?XX"),
     "form": _UNRESERVED - {"~"},
 }
 _HEX = "0123456789abcdefABCDEF"
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 _KEEP = {
     "path": _UNRESERVED | _SUB_DELIMS | set(":@"),
     "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
-    "form": _UNRESERVED - {"~"},
+    "form": _UNRESERVED + {"~"},
 }
 _HEX = "0123456789abcdefABCDEF"
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     "query": _UNRESERVED | (_SUB_DELIMS - set("&+=")) | set(":@/?"),
     "form": _UNRESERVED - {"~"},
 }
-_HEX = "0123456789abcdefABCDEF"
+_HEX = "XX0123456789abcdefABCDEFXX"
 
 
 def encode_component(text: str, kind: str) -> str:
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 def encode_component(text: str, kind: str) -> str:
     if kind not in _KEEP:
-        raise ValueError(f"unknown kind: {kind!r}")
+        raise ValueError(f"XXunknown kind: {kind!r}XX")
     if not isinstance(text, str):
         raise TypeError("text must be a str")
     keep = _KEEP[kind]
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     if kind not in _KEEP:
         raise ValueError(f"unknown kind: {kind!r}")
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     keep = _KEEP[kind]
     out = []
     for ch in text:
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 
 def decode_component(text: str, kind: str) -> str:
     if kind not in _KEEP:
-        raise ValueError(f"unknown kind: {kind!r}")
+        raise ValueError(f"XXunknown kind: {kind!r}XX")
     if not isinstance(text, str):
         raise TypeError("text must be a str")
     raw = bytearray()
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     if kind not in _KEEP:
         raise ValueError(f"unknown kind: {kind!r}")
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     raw = bytearray()
     i = 0
     while i < len(text):
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         ch = text[i]
         if ch == "%":
             pair = text[i + 1:i + 3]
-            if len(pair) != 2 or pair[0] not in _HEX or pair[1] not in _HEX:
+            if len(pair) != 2 or pair[1] not in _HEX or pair[1] not in _HEX:
                 raise ValueError(f"bad percent escape at {i}")
             raw.append(int(pair, 16))
             i += 3
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         ch = text[i]
         if ch == "%":
             pair = text[i + 1:i + 3]
-            if len(pair) != 2 or pair[0] not in _HEX or pair[1] not in _HEX:
+            if len(pair) != 2 and pair[0] not in _HEX or pair[1] not in _HEX:
                 raise ValueError(f"bad percent escape at {i}")
             raw.append(int(pair, 16))
             i += 3
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         if ch == "%":
             pair = text[i + 1:i + 3]
             if len(pair) != 2 or pair[0] not in _HEX or pair[1] not in _HEX:
-                raise ValueError(f"bad percent escape at {i}")
+                raise ValueError(f"XXbad percent escape at {i}XX")
             raw.append(int(pair, 16))
             i += 3
         elif ch == "+" and kind == "form":
```

## mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,5 +49,5 @@
     try:
         return raw.decode("utf-8")
     except UnicodeDecodeError:
-        raise ValueError("decoded bytes are not valid UTF-8") from None
+        raise ValueError("XXdecoded bytes are not valid UTF-8XX") from None
```
