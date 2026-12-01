# task378 / tests_hidden: 20 surviving mutants

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _decode(text: str) -> str:
-    text = text.replace("+", " ")
+    text = text.replace("XX+XX", " ")
     if _BAD_ESCAPE.search(text):
         raise ValueError(f"invalid percent escape in {text!r}")
     try:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _decode(text: str) -> str:
-    text = text.replace("+", " ")
+    text = text.replace("+", "XX XX")
     if _BAD_ESCAPE.search(text):
         raise ValueError(f"invalid percent escape in {text!r}")
     try:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 def _decode(text: str) -> str:
     text = text.replace("+", " ")
     if _BAD_ESCAPE.search(text):
-        raise ValueError(f"invalid percent escape in {text!r}")
+        raise ValueError(f"XXinvalid percent escape in {text!r}XX")
     try:
         return unquote(text, encoding="utf-8", errors="strict")
     except UnicodeDecodeError as exc:
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     try:
         return unquote(text, encoding="utf-8", errors="strict")
     except UnicodeDecodeError as exc:
-        raise ValueError(f"invalid UTF-8 in {text!r}") from exc
+        raise ValueError(f"XXinvalid UTF-8 in {text!r}XX") from exc
 
 
 def normalize_query(
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 def normalize_query(
     query: str,
     sort: bool = True,
-    drop_empty: bool = False,
+    drop_empty: bool = True,
     blacklist: tuple[str, ...] = (),
 ) -> str:
     pairs: list[tuple[str, str]] = []
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     pairs: list[tuple[str, str]] = []
     for piece in query.split("&"):
         if piece == "":
-            continue
+            break
         raw_key, _, raw_value = piece.partition("=")
         key, value = _decode(raw_key), _decode(raw_value)
         if key in blacklist:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         key, value = _decode(raw_key), _decode(raw_value)
         if key in blacklist:
             continue
-        if drop_empty and value == "":
+        if drop_empty and value != "":
             continue
         pairs.append((key, value))
     if sort:
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         key, value = _decode(raw_key), _decode(raw_value)
         if key in blacklist:
             continue
-        if drop_empty and value == "":
+        if drop_empty and value == "XXXX":
             continue
         pairs.append((key, value))
     if sort:
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         key, value = _decode(raw_key), _decode(raw_value)
         if key in blacklist:
             continue
-        if drop_empty and value == "":
+        if drop_empty or value == "":
             continue
         pairs.append((key, value))
     if sort:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         if key in blacklist:
             continue
         if drop_empty and value == "":
-            continue
+            break
         pairs.append((key, value))
     if sort:
         pairs.sort(key=lambda kv: (kv[0], kv[1]))
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         pairs.append((key, value))
     if sort:
         pairs.sort(key=lambda kv: (kv[0], kv[1]))
-    return "&".join(f"{quote(k, safe='')}={quote(v, safe='')}" for k, v in pairs)
+    return "&".join(f"{quote(k, safe='XXXX')}={quote(v, safe='')}" for k, v in pairs)
 
 
 def canonical_url(url: str, **kwargs) -> str:
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         pairs.append((key, value))
     if sort:
         pairs.sort(key=lambda kv: (kv[0], kv[1]))
-    return "&".join(f"{quote(k, safe='')}={quote(v, safe='')}" for k, v in pairs)
+    return "&".join(f"{quote(k, safe='')}={quote(v, safe='XXXX')}" for k, v in pairs)
 
 
 def canonical_url(url: str, **kwargs) -> str:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     parts = urlsplit(url)
     scheme = parts.scheme.lower()
     host = parts.hostname
-    if not scheme or not host:
+    if not scheme and not host:
         raise ValueError("url needs a scheme and a host")
     port = parts.port
     if ":" in host:
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     scheme = parts.scheme.lower()
     host = parts.hostname
     if not scheme or not host:
-        raise ValueError("url needs a scheme and a host")
+        raise ValueError("XXurl needs a scheme and a hostXX")
     port = parts.port
     if ":" in host:
         host = f"[{host}]"
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
     netloc = host
     if port is not None and _DEFAULT_PORTS.get(scheme) != port:
         netloc = f"{host}:{port}"
-    if "@" in parts.netloc:
+    if "XX@XX" in parts.netloc:
         userinfo = parts.netloc.rpartition("@")[0]
         netloc = f"{userinfo}@{netloc}"
     query = normalize_query(parts.query, **kwargs)
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
     if port is not None and _DEFAULT_PORTS.get(scheme) != port:
         netloc = f"{host}:{port}"
     if "@" in parts.netloc:
-        userinfo = parts.netloc.rpartition("@")[0]
+        userinfo = parts.netloc.rpartition("XX@XX")[0]
         netloc = f"{userinfo}@{netloc}"
     query = normalize_query(parts.query, **kwargs)
     return urlunsplit((scheme, netloc, parts.path, query, parts.fragment))
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
     if port is not None and _DEFAULT_PORTS.get(scheme) != port:
         netloc = f"{host}:{port}"
     if "@" in parts.netloc:
-        userinfo = parts.netloc.rpartition("@")[0]
+        userinfo = parts.netloc.rpartition("@")[1]
         netloc = f"{userinfo}@{netloc}"
     query = normalize_query(parts.query, **kwargs)
     return urlunsplit((scheme, netloc, parts.path, query, parts.fragment))
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
     if port is not None and _DEFAULT_PORTS.get(scheme) != port:
         netloc = f"{host}:{port}"
     if "@" in parts.netloc:
-        userinfo = parts.netloc.rpartition("@")[0]
+        userinfo = None
         netloc = f"{userinfo}@{netloc}"
     query = normalize_query(parts.query, **kwargs)
     return urlunsplit((scheme, netloc, parts.path, query, parts.fragment))
```

## mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         netloc = f"{host}:{port}"
     if "@" in parts.netloc:
         userinfo = parts.netloc.rpartition("@")[0]
-        netloc = f"{userinfo}@{netloc}"
+        netloc = f"XX{userinfo}@{netloc}XX"
     query = normalize_query(parts.query, **kwargs)
     return urlunsplit((scheme, netloc, parts.path, query, parts.fragment))
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
         netloc = f"{host}:{port}"
     if "@" in parts.netloc:
         userinfo = parts.netloc.rpartition("@")[0]
-        netloc = f"{userinfo}@{netloc}"
+        netloc = None
     query = normalize_query(parts.query, **kwargs)
     return urlunsplit((scheme, netloc, parts.path, query, parts.fragment))
```
