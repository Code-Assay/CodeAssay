# task318 / tests: 13 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import math
 from typing import Any
 
-_FIELDS = ("x", "y", "label")
+_FIELDS = None
 
 
 def _number(value: Any, name: str) -> float:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _number(value: Any, name: str) -> float:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
-        raise TypeError(f"{name} must be a number")
+        raise TypeError(f"XX{name} must be a numberXX")
     return float(value)
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 
 class Point:
-    __slots__ = _FIELDS
+    __slots__ = None
 
     def __init__(self, x: float, y: float, label: str = "") -> None:
         if not isinstance(label, str):
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
 
     def __init__(self, x: float, y: float, label: str = "") -> None:
         if not isinstance(label, str):
-            raise TypeError("label must be str")
+            raise TypeError("XXlabel must be strXX")
         object.__setattr__(self, "x", _number(x, "x"))
         object.__setattr__(self, "y", _number(y, "y"))
         object.__setattr__(self, "label", label)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     def __init__(self, x: float, y: float, label: str = "") -> None:
         if not isinstance(label, str):
             raise TypeError("label must be str")
-        object.__setattr__(self, "x", _number(x, "x"))
+        object.__setattr__(self, "x", _number(x, "XXxXX"))
         object.__setattr__(self, "y", _number(y, "y"))
         object.__setattr__(self, "label", label)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if not isinstance(label, str):
             raise TypeError("label must be str")
         object.__setattr__(self, "x", _number(x, "x"))
-        object.__setattr__(self, "y", _number(y, "y"))
+        object.__setattr__(self, "y", _number(y, "XXyXX"))
         object.__setattr__(self, "label", label)
 
     def __setattr__(self, name: str, value: Any) -> None:
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         object.__setattr__(self, "label", label)
 
     def __setattr__(self, name: str, value: Any) -> None:
-        raise AttributeError("Point is immutable")
+        raise AttributeError("XXPoint is immutableXX")
 
     def __delattr__(self, name: str) -> None:
         raise AttributeError("Point is immutable")
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         raise AttributeError("Point is immutable")
 
     def __delattr__(self, name: str) -> None:
-        raise AttributeError("Point is immutable")
+        raise AttributeError("XXPoint is immutableXX")
 
     def with_(self, **changes: Any) -> "Point":
         unknown = set(changes) - set(_FIELDS)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         raise AttributeError("Point is immutable")
 
     def with_(self, **changes: Any) -> "Point":
-        unknown = set(changes) - set(_FIELDS)
+        unknown = None
         if unknown:
             raise TypeError(f"unknown fields: {sorted(unknown)}")
         values = {name: getattr(self, name) for name in _FIELDS}
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     def with_(self, **changes: Any) -> "Point":
         unknown = set(changes) - set(_FIELDS)
         if unknown:
-            raise TypeError(f"unknown fields: {sorted(unknown)}")
+            raise TypeError(f"XXunknown fields: {sorted(unknown)}XX")
         values = {name: getattr(self, name) for name in _FIELDS}
         values.update(changes)
         return Point(**values)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         return Point(**values)
 
     def translated(self, dx: float, dy: float) -> "Point":
-        return Point(self.x + _number(dx, "dx"), self.y + _number(dy, "dy"), self.label)
+        return Point(self.x + _number(dx, "XXdxXX"), self.y + _number(dy, "dy"), self.label)
 
     def distance_to(self, other: "Point") -> float:
         if not isinstance(other, Point):
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         return Point(**values)
 
     def translated(self, dx: float, dy: float) -> "Point":
-        return Point(self.x + _number(dx, "dx"), self.y + _number(dy, "dy"), self.label)
+        return Point(self.x + _number(dx, "dx"), self.y + _number(dy, "XXdyXX"), self.label)
 
     def distance_to(self, other: "Point") -> float:
         if not isinstance(other, Point):
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
 
     def distance_to(self, other: "Point") -> float:
         if not isinstance(other, Point):
-            raise TypeError("other must be a Point")
+            raise TypeError("XXother must be a PointXX")
         return math.hypot(self.x - other.x, self.y - other.y)
 
     def _key(self) -> tuple[float, float, str]:
```
