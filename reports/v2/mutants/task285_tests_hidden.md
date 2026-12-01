# task285 / tests_hidden: 24 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def _resampled(sample, statistic, n_resamples, rng):
-    if not isinstance(sample, list) or not sample:
+    if not isinstance(sample, list) and not sample:
         raise ValueError("sample must be a non-empty list")
     if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
         raise ValueError("n_resamples must be an int >= 1")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def _resampled(sample, statistic, n_resamples, rng):
     if not isinstance(sample, list) or not sample:
-        raise ValueError("sample must be a non-empty list")
+        raise ValueError("XXsample must be a non-empty listXX")
     if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
         raise ValueError("n_resamples must be an int >= 1")
     if not callable(statistic):
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _resampled(sample, statistic, n_resamples, rng):
     if not isinstance(sample, list) or not sample:
         raise ValueError("sample must be a non-empty list")
-    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
+    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples <= 1:
         raise ValueError("n_resamples must be an int >= 1")
     if not callable(statistic):
         raise TypeError("statistic must be callable")
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _resampled(sample, statistic, n_resamples, rng):
     if not isinstance(sample, list) or not sample:
         raise ValueError("sample must be a non-empty list")
-    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
+    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 2:
         raise ValueError("n_resamples must be an int >= 1")
     if not callable(statistic):
         raise TypeError("statistic must be callable")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _resampled(sample, statistic, n_resamples, rng):
     if not isinstance(sample, list) or not sample:
         raise ValueError("sample must be a non-empty list")
-    if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
+    if isinstance(n_resamples, bool) and not isinstance(n_resamples, int) or n_resamples < 1:
         raise ValueError("n_resamples must be an int >= 1")
     if not callable(statistic):
         raise TypeError("statistic must be callable")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if not isinstance(sample, list) or not sample:
         raise ValueError("sample must be a non-empty list")
     if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
-        raise ValueError("n_resamples must be an int >= 1")
+        raise ValueError("XXn_resamples must be an int >= 1XX")
     if not callable(statistic):
         raise TypeError("statistic must be callable")
     if rng is None:
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if isinstance(n_resamples, bool) or not isinstance(n_resamples, int) or n_resamples < 1:
         raise ValueError("n_resamples must be an int >= 1")
     if not callable(statistic):
-        raise TypeError("statistic must be callable")
+        raise TypeError("XXstatistic must be callableXX")
     if rng is None:
         rng = random.Random(0)
     k = len(sample)
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     return [statistic(rng.choices(sample, k=k)) for _ in range(n_resamples)]
 
 
-def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
+def bootstrap_ci(sample, statistic, n_resamples: int = 1001, confidence: float = 0.95, rng=None):
     if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
-    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
+    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence < 1:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
-    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
+    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence <= 1:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
-    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
+    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 2:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
-    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
+    if isinstance(confidence, bool) and not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
 def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
     if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
-        raise ValueError("confidence must be strictly between 0 and 1")
+        raise ValueError("XXconfidence must be strictly between 0 and 1XX")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
-    lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
+    lo_rank = max(2, math.ceil(alpha / 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
-    lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
+    lo_rank = max(1, math.ceil(alpha * 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
-    lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
+    lo_rank = max(1, math.ceil(alpha / 3 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
-    lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
+    lo_rank = max(1, math.ceil(alpha / 2 / n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
-    hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
+    hi_rank = max(2, math.ceil((1 - alpha / 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
-    hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
+    hi_rank = max(1, math.ceil((1 - alpha * 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
-    hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
+    hi_rank = max(1, math.ceil((1 - alpha / 3) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
-    return stats[lo_rank - 1], stats[hi_rank - 1]
+    return stats[lo_rank + 1], stats[hi_rank - 1]
 
 
 def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
-    return stats[lo_rank - 1], stats[hi_rank - 1]
+    return stats[lo_rank - 2], stats[hi_rank - 1]
 
 
 def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
-    return stats[lo_rank - 1], stats[hi_rank - 1]
+    return stats[lo_rank - 1], stats[hi_rank - 2]
 
 
 def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,6 +26,6 @@
     return stats[lo_rank - 1], stats[hi_rank - 1]
 
 
-def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
+def bootstrap_se(sample, statistic, n_resamples: int = 1001, rng=None) -> float:
     return statistics.pstdev(_resampled(sample, statistic, n_resamples, rng))
```
