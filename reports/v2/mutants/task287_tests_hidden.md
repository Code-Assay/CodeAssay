# task287 / tests_hidden: 16 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def _check_points(points) -> None:
     if not isinstance(points, list) or not points:
-        raise ValueError("points must be a non-empty list")
+        raise ValueError("XXpoints must be a non-empty listXX")
     for p in points:
         if (not isinstance(p, tuple) or len(p) != 2
                 or any(isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c) for c in p)):
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         raise ValueError("points must be a non-empty list")
     for p in points:
         if (not isinstance(p, tuple) or len(p) != 2
-                or any(isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c) for c in p)):
+                or any(isinstance(c, bool) and not isinstance(c, (int, float)) or not math.isfinite(c) for c in p)):
             raise ValueError("each point must be a pair of finite numbers")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     if not isinstance(points, list) or not points:
         raise ValueError("points must be a non-empty list")
     for p in points:
-        if (not isinstance(p, tuple) or len(p) != 2
+        if (not isinstance(p, tuple) and len(p) != 2
                 or any(isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c) for c in p)):
             raise ValueError("each point must be a pair of finite numbers")
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     for p in points:
         if (not isinstance(p, tuple) or len(p) != 2
                 or any(isinstance(c, bool) or not isinstance(c, (int, float)) or not math.isfinite(c) for c in p)):
-            raise ValueError("each point must be a pair of finite numbers")
+            raise ValueError("XXeach point must be a pair of finite numbersXX")
 
 
 def _sq(a, b) -> float:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     return best
 
 
-def kmeans(points, k: int, iterations: int = 100, rng=None):
+def kmeans(points, k: int, iterations: int = 101, rng=None):
     _check_points(points)
     distinct = list(dict.fromkeys(points))
     if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def kmeans(points, k: int, iterations: int = 100, rng=None):
     _check_points(points)
     distinct = list(dict.fromkeys(points))
-    if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
+    if isinstance(k, bool) or not isinstance(k, int) or k <= 1 or k > len(distinct):
         raise ValueError("k must be between 1 and the number of distinct points")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
         raise ValueError("iterations must be >= 1")
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def kmeans(points, k: int, iterations: int = 100, rng=None):
     _check_points(points)
     distinct = list(dict.fromkeys(points))
-    if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
+    if isinstance(k, bool) or not isinstance(k, int) or k < 2 or k > len(distinct):
         raise ValueError("k must be between 1 and the number of distinct points")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
         raise ValueError("iterations must be >= 1")
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def kmeans(points, k: int, iterations: int = 100, rng=None):
     _check_points(points)
     distinct = list(dict.fromkeys(points))
-    if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
+    if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k >= len(distinct):
         raise ValueError("k must be between 1 and the number of distinct points")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
         raise ValueError("iterations must be >= 1")
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     _check_points(points)
     distinct = list(dict.fromkeys(points))
     if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
-        raise ValueError("k must be between 1 and the number of distinct points")
+        raise ValueError("XXk must be between 1 and the number of distinct pointsXX")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     distinct = list(dict.fromkeys(points))
     if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
         raise ValueError("k must be between 1 and the number of distinct points")
-    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
+    if isinstance(iterations, bool) and not isinstance(iterations, int) or iterations < 1:
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
         raise ValueError("k must be between 1 and the number of distinct points")
     if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
-        raise ValueError("iterations must be >= 1")
+        raise ValueError("XXiterations must be >= 1XX")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
     labels = [-1] * len(points)
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
-    labels = [-1] * len(points)
+    labels = [+1] * len(points)
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
-    labels = [-1] * len(points)
+    labels = [-2] * len(points)
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
-    labels = [-1] * len(points)
+    labels = None
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
-            break
+            continue
         labels = new_labels
         sums = [[0.0, 0.0, 0] for _ in range(k)]
         for p, lab in zip(points, labels):
```

## mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,6 +51,6 @@
 
 def inertia(points, centroids, labels) -> float:
     if len(points) != len(labels):
-        raise ValueError("points and labels must have the same length")
+        raise ValueError("XXpoints and labels must have the same lengthXX")
     return sum(_sq(p, centroids[lab]) for p, lab in zip(points, labels))
```
