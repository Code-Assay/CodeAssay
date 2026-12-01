# task327 / tests_hidden: 8 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _dimension(value: Any, name: str) -> float:
-    if isinstance(value, bool) or not isinstance(value, (int, float)):
+    if isinstance(value, bool) and not isinstance(value, (int, float)):
         raise TypeError(f"{name} must be a number")
     if not math.isfinite(value) or value <= 0:
         raise ValueError(f"{name} must be > 0")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _dimension(value: Any, name: str) -> float:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
-        raise TypeError(f"{name} must be a number")
+        raise TypeError(f"XX{name} must be a numberXX")
     if not math.isfinite(value) or value <= 0:
         raise ValueError(f"{name} must be > 0")
     return float(value)
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _dimension(value: Any, name: str) -> float:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
         raise TypeError(f"{name} must be a number")
-    if not math.isfinite(value) or value <= 0:
+    if not math.isfinite(value) or value < 0:
         raise ValueError(f"{name} must be > 0")
     return float(value)
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if isinstance(value, bool) or not isinstance(value, (int, float)):
         raise TypeError(f"{name} must be a number")
     if not math.isfinite(value) or value <= 0:
-        raise ValueError(f"{name} must be > 0")
+        raise ValueError(f"XX{name} must be > 0XX")
     return float(value)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def _check_renderer(renderer: Any) -> Any:
     for name in ("render_circle", "render_rectangle"):
         if not callable(getattr(renderer, name, None)):
-            raise TypeError(f"renderer lacks callable {name}")
+            raise TypeError(f"XXrenderer lacks callable {name}XX")
     return renderer
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 class Circle(Shape):
     def __init__(self, renderer: Any, radius: float) -> None:
         super().__init__(renderer)
-        self.radius = _dimension(radius, "radius")
+        self.radius = _dimension(radius, "XXradiusXX")
 
     def draw(self) -> str:
         return self.renderer.render_circle(self.radius)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 class Rectangle(Shape):
     def __init__(self, renderer: Any, width: float, height: float) -> None:
         super().__init__(renderer)
-        self.width = _dimension(width, "width")
+        self.width = _dimension(width, "XXwidthXX")
         self.height = _dimension(height, "height")
 
     def draw(self) -> str:
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
     def __init__(self, renderer: Any, width: float, height: float) -> None:
         super().__init__(renderer)
         self.width = _dimension(width, "width")
-        self.height = _dimension(height, "height")
+        self.height = _dimension(height, "XXheightXX")
 
     def draw(self) -> str:
         return self.renderer.render_rectangle(self.width, self.height)
```
