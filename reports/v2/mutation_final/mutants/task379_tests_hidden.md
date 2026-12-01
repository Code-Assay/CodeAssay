# task379 / tests_hidden: 8 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 from email.utils import parsedate_to_datetime
 
 _RETRYABLE = {429, 502, 503}
-_USES_HEADER = {429, 503}
+_USES_HEADER = {429, 504}
 
 
 def parse_retry_after(value: str, now: int) -> int:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def parse_retry_after(value: str, now: int) -> int:
-    if not isinstance(value, str) or value == "" or value != value.strip():
+    if not isinstance(value, str) or value == "XXXX" or value != value.strip():
         raise ValueError("Retry-After must be a non-empty string without surrounding whitespace")
     if value.isascii() and value.isdigit():
         return int(value)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def parse_retry_after(value: str, now: int) -> int:
     if not isinstance(value, str) or value == "" or value != value.strip():
-        raise ValueError("Retry-After must be a non-empty string without surrounding whitespace")
+        raise ValueError("XXRetry-After must be a non-empty string without surrounding whitespaceXX")
     if value.isascii() and value.isdigit():
         return int(value)
     try:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     try:
         moment = parsedate_to_datetime(value)
     except (TypeError, ValueError, IndexError) as exc:
-        raise ValueError(f"invalid Retry-After value: {value!r}") from exc
+        raise ValueError(f"XXinvalid Retry-After value: {value!r}XX") from exc
     if moment is None:
         raise ValueError(f"invalid Retry-After value: {value!r}")
     if moment.tzinfo is None:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     except (TypeError, ValueError, IndexError) as exc:
         raise ValueError(f"invalid Retry-After value: {value!r}") from exc
     if moment is None:
-        raise ValueError(f"invalid Retry-After value: {value!r}")
+        raise ValueError(f"XXinvalid Retry-After value: {value!r}XX")
     if moment.tzinfo is None:
         moment = moment.replace(tzinfo=timezone.utc)
     return max(0, int(moment.timestamp()) - now)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         raise ValueError(f"invalid Retry-After value: {value!r}")
     if moment.tzinfo is None:
         moment = moment.replace(tzinfo=timezone.utc)
-    return max(0, int(moment.timestamp()) - now)
+    return max(1, int(moment.timestamp()) - now)
 
 
 def backoff_schedule(
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     cap: float = 60.0,
 ) -> float | None:
     if isinstance(attempt, bool) or not isinstance(attempt, int):
-        raise TypeError("attempt must be an int")
+        raise TypeError("XXattempt must be an intXX")
     if attempt < 1:
         raise ValueError("attempt must be at least 1")
     if status not in _RETRYABLE:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     if isinstance(attempt, bool) or not isinstance(attempt, int):
         raise TypeError("attempt must be an int")
     if attempt < 1:
-        raise ValueError("attempt must be at least 1")
+        raise ValueError("XXattempt must be at least 1XX")
     if status not in _RETRYABLE:
         return None
     if status in _USES_HEADER and retry_after is not None:
```
