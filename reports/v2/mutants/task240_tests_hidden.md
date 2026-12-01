# task240 / tests_hidden: 7 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     """Expiring session tokens stored only as SHA-256 digests."""
 
     def __init__(self, ttl_seconds: float, token_bytes=None) -> None:
-        if (isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float))
+        if (isinstance(ttl_seconds, bool) and not isinstance(ttl_seconds, (int, float))
                 or not math.isfinite(ttl_seconds) or ttl_seconds <= 0):
             raise ValueError("ttl_seconds must be a positive number")
         self._ttl = float(ttl_seconds)
```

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

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         return self.create(entry["user_id"], now)
 
     def revoke(self, token: str) -> bool:
-        return self._sessions.pop(self._key(token), None) is not None
+        return self._sessions.pop(self._key(token), None) is  None
 
     def revoke_all(self, user_id) -> int:
         doomed = [k for k, e in self._sessions.items() if e["user_id"] == user_id]
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         return len(doomed)
 
     def active_count(self, now: float) -> int:
-        expired = [k for k, e in self._sessions.items() if now >= e["expires_at"]]
+        expired = [k for k, e in self._sessions.items() if now > e["expires_at"]]
         for k in expired:
             del self._sessions[k]
         return len(self._sessions)
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         return len(doomed)
 
     def active_count(self, now: float) -> int:
-        expired = [k for k, e in self._sessions.items() if now >= e["expires_at"]]
+        expired = [k for k, e in self._sessions.items() if now >= e["XXexpires_atXX"]]
         for k in expired:
             del self._sessions[k]
         return len(self._sessions)
```
