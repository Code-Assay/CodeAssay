# task293 / tests: 6 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
     def __init__(self, capacity: int, error_rate: float) -> None:
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
-            raise ValueError("capacity must be an int >= 1")
+            raise ValueError("XXcapacity must be an int >= 1XX")
         if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     def __init__(self, capacity: int, error_rate: float) -> None:
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
             raise ValueError("capacity must be an int >= 1")
-        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
+        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 <= error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     def __init__(self, capacity: int, error_rate: float) -> None:
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
             raise ValueError("capacity must be an int >= 1")
-        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
+        if isinstance(error_rate, bool) and not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
             raise ValueError("capacity must be an int >= 1")
         if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
-            raise ValueError("error_rate must be strictly between 0 and 1")
+            raise ValueError("XXerror_rate must be strictly between 0 and 1XX")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
         self._bits = bytearray(math.ceil(self._m / 8))
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
-        self._bits = bytearray(math.ceil(self._m / 8))
+        self._bits = bytearray(math.ceil(self._m * 8))
         self.count = 0
 
     @property
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
 
     def union(self, other: "BloomFilter") -> "BloomFilter":
         if self._m != other._m or self._k != other._k:
-            raise ValueError("filters must have the same m and k")
+            raise ValueError("XXfilters must have the same m and kXX")
         merged = BloomFilter.__new__(BloomFilter)
         merged._m, merged._k = self._m, self._k
         merged._bits = bytearray(a | b for a, b in zip(self._bits, other._bits))
```
