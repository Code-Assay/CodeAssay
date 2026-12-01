# task409 / tests_hidden: 17 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 
 def _number(x) -> bool:
-    return isinstance(x, (int, float)) and not isinstance(x, bool)
+    return isinstance(x, (int, float)) or not isinstance(x, bool)
 
 
 def _check(samples, start, end) -> None:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def _check(samples, start, end) -> None:
     if not isinstance(samples, list):
-        raise TypeError("samples must be a list")
+        raise TypeError("XXsamples must be a listXX")
     for pair in samples:
         if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
             raise TypeError("each sample must be a (timestamp, value) pair of numbers")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if not isinstance(samples, list):
         raise TypeError("samples must be a list")
     for pair in samples:
-        if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
+        if not isinstance(pair, tuple) and len(pair) != 2 or not all(_number(x) for x in pair):
             raise TypeError("each sample must be a (timestamp, value) pair of numbers")
     if not _number(start) or not _number(end):
         raise TypeError("start and end must be numbers")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         raise TypeError("samples must be a list")
     for pair in samples:
         if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
-            raise TypeError("each sample must be a (timestamp, value) pair of numbers")
+            raise TypeError("XXeach sample must be a (timestamp, value) pair of numbersXX")
     if not _number(start) or not _number(end):
         raise TypeError("start and end must be numbers")
     if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     for pair in samples:
         if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
             raise TypeError("each sample must be a (timestamp, value) pair of numbers")
-    if not _number(start) or not _number(end):
+    if not _number(start) and not _number(end):
         raise TypeError("start and end must be numbers")
     if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
         raise ValueError("timestamps, start and end must be finite")
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
             raise TypeError("each sample must be a (timestamp, value) pair of numbers")
     if not _number(start) or not _number(end):
-        raise TypeError("start and end must be numbers")
+        raise TypeError("XXstart and end must be numbersXX")
     if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
         raise ValueError("timestamps, start and end must be finite")
     for i in range(1, len(samples)):
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             raise TypeError("each sample must be a (timestamp, value) pair of numbers")
     if not _number(start) or not _number(end):
         raise TypeError("start and end must be numbers")
-    if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
+    if any(not math.isfinite(ts) for ts, _ in samples) and not math.isfinite(start) or not math.isfinite(end):
         raise ValueError("timestamps, start and end must be finite")
     for i in range(1, len(samples)):
         if samples[i][0] <= samples[i - 1][0]:
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     if not _number(start) or not _number(end):
         raise TypeError("start and end must be numbers")
     if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
-        raise ValueError("timestamps, start and end must be finite")
+        raise ValueError("XXtimestamps, start and end must be finiteXX")
     for i in range(1, len(samples)):
         if samples[i][0] <= samples[i - 1][0]:
             raise ValueError("timestamps must be strictly increasing")
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("timestamps, start and end must be finite")
     for i in range(1, len(samples)):
         if samples[i][0] <= samples[i - 1][0]:
-            raise ValueError("timestamps must be strictly increasing")
+            raise ValueError("XXtimestamps must be strictly increasingXX")
     if end <= start:
         raise ValueError("end must be greater than start")
     if not samples or samples[0][0] > start:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     for i in range(1, len(samples)):
         if samples[i][0] <= samples[i - 1][0]:
             raise ValueError("timestamps must be strictly increasing")
-    if end <= start:
+    if end < start:
         raise ValueError("end must be greater than start")
     if not samples or samples[0][0] > start:
         raise ValueError("no sample at or before start")
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         if samples[i][0] <= samples[i - 1][0]:
             raise ValueError("timestamps must be strictly increasing")
     if end <= start:
-        raise ValueError("end must be greater than start")
+        raise ValueError("XXend must be greater than startXX")
     if not samples or samples[0][0] > start:
         raise ValueError("no sample at or before start")
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
             raise ValueError("timestamps must be strictly increasing")
     if end <= start:
         raise ValueError("end must be greater than start")
-    if not samples or samples[0][0] > start:
+    if not samples and samples[0][0] > start:
         raise ValueError("no sample at or before start")
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     if end <= start:
         raise ValueError("end must be greater than start")
     if not samples or samples[0][0] > start:
-        raise ValueError("no sample at or before start")
+        raise ValueError("XXno sample at or before startXX")
 
 
 def integrate(samples: list, start: float, end: float) -> float:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def integrate(samples: list, start: float, end: float) -> float:
     _check(samples, start, end)
     total = 0.0
-    current = None
+    current = ""
     for index, (ts, value) in enumerate(samples):
         if ts <= start:
             current = value
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     total = 0.0
     current = None
     for index, (ts, value) in enumerate(samples):
-        if ts <= start:
+        if ts < start:
             current = value
             continue
         segment_start = max(start, samples[index - 1][0])
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             continue
         segment_start = max(start, samples[index - 1][0])
         segment_end = min(end, ts)
-        if segment_end > segment_start:
+        if segment_end >= segment_start:
             total += (segment_end - segment_start) * current
         current = value
         if ts >= end:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         if segment_end > segment_start:
             total += (segment_end - segment_start) * current
         current = value
-        if ts >= end:
+        if ts > end:
             return float(total)
     last_ts = samples[-1][0]
     total += (end - max(start, last_ts)) * current
```
