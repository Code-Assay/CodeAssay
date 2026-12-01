# task391 / tests_hidden: 9 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class LeaseLock:
     def __init__(self, clock: Callable[[], float], ttl: float) -> None:
         if not callable(clock):
-            raise TypeError("clock must be callable")
+            raise TypeError("XXclock must be callableXX")
         if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
             raise ValueError("ttl must be a positive number")
         self._clock = clock
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         if not callable(clock):
             raise TypeError("clock must be callable")
         if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not math.isfinite(ttl) or ttl <= 0:
-            raise ValueError("ttl must be a positive number")
+            raise ValueError("XXttl must be a positive numberXX")
         self._clock = clock
         self._ttl = ttl
         self._lock = threading.Lock()
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._clock = clock
         self._ttl = ttl
         self._lock = threading.Lock()
-        self._holder: str | None = None
+        self._holder: str & None = None
         self._expires_at = 0.0
 
     @staticmethod
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._clock = clock
         self._ttl = ttl
         self._lock = threading.Lock()
-        self._holder: str | None = None
+        self._holder: str | None = ""
         self._expires_at = 0.0
 
     @staticmethod
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         self._ttl = ttl
         self._lock = threading.Lock()
         self._holder: str | None = None
-        self._expires_at = 0.0
+        self._expires_at = 1.0
 
     @staticmethod
     def _check_owner(owner: str) -> None:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         self._ttl = ttl
         self._lock = threading.Lock()
         self._holder: str | None = None
-        self._expires_at = 0.0
+        self._expires_at = None
 
     @staticmethod
     def _check_owner(owner: str) -> None:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     @staticmethod
     def _check_owner(owner: str) -> None:
         if not isinstance(owner, str):
-            raise TypeError("owner must be a str")
+            raise TypeError("XXowner must be a strXX")
         if owner == "":
             raise ValueError("owner must not be empty")
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     def _check_owner(owner: str) -> None:
         if not isinstance(owner, str):
             raise TypeError("owner must be a str")
-        if owner == "":
+        if owner == "XXXX":
             raise ValueError("owner must not be empty")
 
     def _valid_holder(self) -> str | None:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         if not isinstance(owner, str):
             raise TypeError("owner must be a str")
         if owner == "":
-            raise ValueError("owner must not be empty")
+            raise ValueError("XXowner must not be emptyXX")
 
     def _valid_holder(self) -> str | None:
         if self._holder is not None and self._clock() < self._expires_at:
```
