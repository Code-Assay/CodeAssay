# task390 / tests_hidden: 6 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def _number_at_least(value: Any, minimum: float, strict: bool, name: str) -> float:
     if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
-        raise ValueError(f"{name} must be a finite number")
+        raise ValueError(f"XX{name} must be a finite numberXX")
     if value < minimum or (strict and value == minimum):
         raise ValueError(f"{name} is out of range")
     return value
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
         raise ValueError(f"{name} must be a finite number")
     if value < minimum or (strict and value == minimum):
-        raise ValueError(f"{name} is out of range")
+        raise ValueError(f"XX{name} is out of rangeXX")
     return value
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         clock: Callable[[], float],
         sleep: Callable[[float], Awaitable[None]],
     ) -> None:
-        self._rate = _number_at_least(rate, 1, False, "rate")
+        self._rate = _number_at_least(rate, 1, False, "XXrateXX")
         self._per = _number_at_least(per, 0, True, "per")
         if not callable(clock) or not callable(sleep):
             raise TypeError("clock and sleep must be callable")
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         sleep: Callable[[float], Awaitable[None]],
     ) -> None:
         self._rate = _number_at_least(rate, 1, False, "rate")
-        self._per = _number_at_least(per, 0, True, "per")
+        self._per = _number_at_least(per, 0, True, "XXperXX")
         if not callable(clock) or not callable(sleep):
             raise TypeError("clock and sleep must be callable")
         self._clock = clock
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     ) -> None:
         self._rate = _number_at_least(rate, 1, False, "rate")
         self._per = _number_at_least(per, 0, True, "per")
-        if not callable(clock) or not callable(sleep):
+        if not callable(clock) and not callable(sleep):
             raise TypeError("clock and sleep must be callable")
         self._clock = clock
         self._sleep = sleep
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         self._rate = _number_at_least(rate, 1, False, "rate")
         self._per = _number_at_least(per, 0, True, "per")
         if not callable(clock) or not callable(sleep):
-            raise TypeError("clock and sleep must be callable")
+            raise TypeError("XXclock and sleep must be callableXX")
         self._clock = clock
         self._sleep = sleep
         self._tokens = float(self._rate)
```
