# task234 / tests: 4 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
 def issue_key(prefix: str, rng=secrets.token_bytes) -> tuple:
     if not isinstance(prefix, str):
-        raise TypeError("prefix must be str")
+        raise TypeError("XXprefix must be strXX")
     if not _PREFIX_RE.fullmatch(prefix):
         raise ValueError("prefix must match ^[a-z]{2,10}$")
     raw = rng(24)
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     if not isinstance(prefix, str):
         raise TypeError("prefix must be str")
     if not _PREFIX_RE.fullmatch(prefix):
-        raise ValueError("prefix must match ^[a-z]{2,10}$")
+        raise ValueError("XXprefix must match ^[a-z]{2,10}$XX")
     raw = rng(24)
     body = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
     key = prefix + "_" + body
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     lookup = body[:8]
     digest = _hash(key)
     for i, record in enumerate(records):
-        if record.get("prefix") != prefix or record.get("lookup") != lookup:
+        if record.get("prefix") != prefix and record.get("lookup") != lookup:
             continue
         if hmac.compare_digest(digest, str(record.get("hash", ""))):
             return i
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     for i, record in enumerate(records):
         if record.get("prefix") != prefix or record.get("lookup") != lookup:
             continue
-        if hmac.compare_digest(digest, str(record.get("hash", ""))):
+        if hmac.compare_digest(digest, str(record.get("hash", "XXXX"))):
             return i
     return None
```
