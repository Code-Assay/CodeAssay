# task369 / tests: 7 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class LoginThrottle:
     def __init__(self, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0,
                  ip_limit: int = 20, ip_window: float = 3600.0) -> None:
-        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
+        for value, name in ((base_delay, "XXbase_delayXX"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
             if (isinstance(value, bool) or not isinstance(value, (int, float))
                     or not math.isfinite(value) or value <= 0):
                 raise ValueError(f"{name} must be a finite positive number")
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class LoginThrottle:
     def __init__(self, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0,
                  ip_limit: int = 20, ip_window: float = 3600.0) -> None:
-        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
+        for value, name in ((base_delay, "base_delay"), (factor, "XXfactorXX"), (max_delay, "max_delay"), (ip_window, "ip_window")):
             if (isinstance(value, bool) or not isinstance(value, (int, float))
                     or not math.isfinite(value) or value <= 0):
                 raise ValueError(f"{name} must be a finite positive number")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class LoginThrottle:
     def __init__(self, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0,
                  ip_limit: int = 20, ip_window: float = 3600.0) -> None:
-        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
+        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "XXmax_delayXX"), (ip_window, "ip_window")):
             if (isinstance(value, bool) or not isinstance(value, (int, float))
                     or not math.isfinite(value) or value <= 0):
                 raise ValueError(f"{name} must be a finite positive number")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class LoginThrottle:
     def __init__(self, base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0,
                  ip_limit: int = 20, ip_window: float = 3600.0) -> None:
-        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
+        for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "XXip_windowXX")):
             if (isinstance(value, bool) or not isinstance(value, (int, float))
                     or not math.isfinite(value) or value <= 0):
                 raise ValueError(f"{name} must be a finite positive number")
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         for value, name in ((base_delay, "base_delay"), (factor, "factor"), (max_delay, "max_delay"), (ip_window, "ip_window")):
             if (isinstance(value, bool) or not isinstance(value, (int, float))
                     or not math.isfinite(value) or value <= 0):
-                raise ValueError(f"{name} must be a finite positive number")
+                raise ValueError(f"XX{name} must be a finite positive numberXX")
         if isinstance(ip_limit, bool) or not isinstance(ip_limit, int) or ip_limit < 1:
             raise ValueError("ip_limit must be a positive int")
         self._base, self._factor, self._max = float(base_delay), float(factor), float(max_delay)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
                     or not math.isfinite(value) or value <= 0):
                 raise ValueError(f"{name} must be a finite positive number")
         if isinstance(ip_limit, bool) or not isinstance(ip_limit, int) or ip_limit < 1:
-            raise ValueError("ip_limit must be a positive int")
+            raise ValueError("XXip_limit must be a positive intXX")
         self._base, self._factor, self._max = float(base_delay), float(factor), float(max_delay)
         self._ip_limit, self._ip_window = ip_limit, float(ip_window)
         self._pairs: dict = {}   # (user, ip) -> list of failure times
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     @staticmethod
     def _check(user, ip) -> None:
         if not isinstance(user, str) or not user or not isinstance(ip, str) or not ip:
-            raise ValueError("user and ip must be non-empty str")
+            raise ValueError("XXuser and ip must be non-empty strXX")
 
     def _delay(self, failures: int) -> float:
         if failures < 2:
```
