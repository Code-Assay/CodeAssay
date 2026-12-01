# task378 / tests: 5 surviving mutants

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
