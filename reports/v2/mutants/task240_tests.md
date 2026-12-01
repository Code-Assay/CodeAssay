# task240 / tests: 3 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
     def __init__(self, ttl_seconds: float, token_bytes=None) -> None:
         if (isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float))
                 or not math.isfinite(ttl_seconds) or ttl_seconds <= 0):
-            raise ValueError("ttl_seconds must be a positive number")
+            raise ValueError("XXttl_seconds must be a positive numberXX")
         self._ttl = float(ttl_seconds)
         self._token_bytes = token_bytes or secrets.token_bytes
         self._sessions: dict[str, dict] = {}
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
     def _new_token(self) -> str:
         raw = self._token_bytes(24)
-        return base64.urlsafe_b64encode(raw).decode().rstrip("=")
+        return base64.urlsafe_b64encode(raw).decode().rstrip("XX=XX")
 
     def _live(self, token: str, now: float) -> dict | None:
         key = self._key(token)
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     def rotate(self, token: str, now: float) -> str:
         entry = self._live(token, now)
         if entry is None:
-            raise KeyError("unknown or expired token")
+            raise KeyError("XXunknown or expired tokenXX")
         del self._sessions[self._key(token)]
         return self.create(entry["user_id"], now)
```
