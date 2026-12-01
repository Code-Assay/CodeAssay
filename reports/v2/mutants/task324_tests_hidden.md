# task324 / tests_hidden: 22 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 
 def _number(value: Any, name: str, minimum: float) -> float:
-    if isinstance(value, bool) or not isinstance(value, (int, float)):
+    if isinstance(value, bool) and not isinstance(value, (int, float)):
         raise TypeError(f"{name} must be a number")
     if not math.isfinite(value):
         raise ValueError(f"{name} must be finite")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def _number(value: Any, name: str, minimum: float) -> float:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
-        raise TypeError(f"{name} must be a number")
+        raise TypeError(f"XX{name} must be a numberXX")
     if not math.isfinite(value):
         raise ValueError(f"{name} must be finite")
     if value < minimum:
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     if isinstance(value, bool) or not isinstance(value, (int, float)):
         raise TypeError(f"{name} must be a number")
     if not math.isfinite(value):
-        raise ValueError(f"{name} must be finite")
+        raise ValueError(f"XX{name} must be finiteXX")
     if value < minimum:
         raise ValueError(f"{name} must be >= {minimum}")
     return float(value)
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if not math.isfinite(value):
         raise ValueError(f"{name} must be finite")
     if value < minimum:
-        raise ValueError(f"{name} must be >= {minimum}")
+        raise ValueError(f"XX{name} must be >= {minimum}XX")
     return float(value)
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 
 def _attempt(attempt: int) -> int:
-    if isinstance(attempt, bool) or not isinstance(attempt, int):
+    if isinstance(attempt, bool) and not isinstance(attempt, int):
         raise TypeError("attempt must be int")
     if attempt < 1:
         raise ValueError("attempt must be >= 1")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 def _attempt(attempt: int) -> int:
     if isinstance(attempt, bool) or not isinstance(attempt, int):
-        raise TypeError("attempt must be int")
+        raise TypeError("XXattempt must be intXX")
     if attempt < 1:
         raise ValueError("attempt must be >= 1")
     return attempt
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     if isinstance(attempt, bool) or not isinstance(attempt, int):
         raise TypeError("attempt must be int")
     if attempt < 1:
-        raise ValueError("attempt must be >= 1")
+        raise ValueError("XXattempt must be >= 1XX")
     return attempt
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 
 class FixedBackoff:
     def __init__(self, seconds: float) -> None:
-        self.seconds = _number(seconds, "seconds", 0)
+        self.seconds = _number(seconds, "XXsecondsXX", 0)
 
     def delay(self, attempt: int) -> float:
         _attempt(attempt)
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
 
 class LinearBackoff:
     def __init__(self, base: float, step: float) -> None:
-        self.base = _number(base, "base", 0)
+        self.base = _number(base, "XXbaseXX", 0)
         self.step = _number(step, "step", 0)
 
     def delay(self, attempt: int) -> float:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
 class LinearBackoff:
     def __init__(self, base: float, step: float) -> None:
         self.base = _number(base, "base", 0)
-        self.step = _number(step, "step", 0)
+        self.step = _number(step, "XXstepXX", 0)
 
     def delay(self, attempt: int) -> float:
         return self.base + self.step * (_attempt(attempt) - 1)
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 class ExponentialBackoff:
     def __init__(self, base: float, factor: float, cap: float) -> None:
-        self.base = _number(base, "base", 0)
+        self.base = _number(base, "XXbaseXX", 0)
         self.factor = _number(factor, "factor", 1)
         self.cap = _number(cap, "cap", 0)
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 class ExponentialBackoff:
     def __init__(self, base: float, factor: float, cap: float) -> None:
         self.base = _number(base, "base", 0)
-        self.factor = _number(factor, "factor", 1)
+        self.factor = _number(factor, "XXfactorXX", 1)
         self.cap = _number(cap, "cap", 0)
 
     def delay(self, attempt: int) -> float:
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 class ExponentialBackoff:
     def __init__(self, base: float, factor: float, cap: float) -> None:
         self.base = _number(base, "base", 0)
-        self.factor = _number(factor, "factor", 1)
+        self.factor = _number(factor, "factor", 2)
         self.cap = _number(cap, "cap", 0)
 
     def delay(self, attempt: int) -> float:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     def __init__(self, base: float, factor: float, cap: float) -> None:
         self.base = _number(base, "base", 0)
         self.factor = _number(factor, "factor", 1)
-        self.cap = _number(cap, "cap", 0)
+        self.cap = _number(cap, "XXcapXX", 0)
 
     def delay(self, attempt: int) -> float:
         exponent = _attempt(attempt) - 1
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
     def __init__(self, base: float, factor: float, cap: float) -> None:
         self.base = _number(base, "base", 0)
         self.factor = _number(factor, "factor", 1)
-        self.cap = _number(cap, "cap", 0)
+        self.cap = _number(cap, "cap", 1)
 
     def delay(self, attempt: int) -> float:
         exponent = _attempt(attempt) - 1
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
         retry_on: tuple[type, ...] = (Exception,),
         give_up_on: tuple[type, ...] = (),
     ) -> None:
-        if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
+        if isinstance(max_attempts, bool) and not isinstance(max_attempts, int):
             raise TypeError("max_attempts must be int")
         if max_attempts < 1:
             raise ValueError("max_attempts must be >= 1")
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
         give_up_on: tuple[type, ...] = (),
     ) -> None:
         if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
-            raise TypeError("max_attempts must be int")
+            raise TypeError("XXmax_attempts must be intXX")
         if max_attempts < 1:
             raise ValueError("max_attempts must be >= 1")
         if not callable(getattr(backoff, "delay", None)):
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         if isinstance(max_attempts, bool) or not isinstance(max_attempts, int):
             raise TypeError("max_attempts must be int")
         if max_attempts < 1:
-            raise ValueError("max_attempts must be >= 1")
+            raise ValueError("XXmax_attempts must be >= 1XX")
         if not callable(getattr(backoff, "delay", None)):
             raise TypeError("backoff must provide a callable delay")
         self.max_attempts = max_attempts
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
         if max_attempts < 1:
             raise ValueError("max_attempts must be >= 1")
         if not callable(getattr(backoff, "delay", None)):
-            raise TypeError("backoff must provide a callable delay")
+            raise TypeError("XXbackoff must provide a callable delayXX")
         self.max_attempts = max_attempts
         self.backoff = backoff
         self.retry_on = tuple(retry_on)
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -76,7 +76,7 @@
         if attempt >= self.max_attempts:
             return False
         if isinstance(exc, self.give_up_on):
-            return False
+            return True
         return isinstance(exc, self.retry_on)
 
     def execute(self, fn: Callable[[], Any], sleep: Callable[[float], None]) -> Any:
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         return isinstance(exc, self.retry_on)
 
     def execute(self, fn: Callable[[], Any], sleep: Callable[[float], None]) -> Any:
-        if not callable(fn) or not callable(sleep):
+        if not callable(fn) and not callable(sleep):
             raise TypeError("fn and sleep must be callable")
         attempt = 1
         while True:
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
 
     def execute(self, fn: Callable[[], Any], sleep: Callable[[float], None]) -> Any:
         if not callable(fn) or not callable(sleep):
-            raise TypeError("fn and sleep must be callable")
+            raise TypeError("XXfn and sleep must be callableXX")
         attempt = 1
         while True:
             try:
```
