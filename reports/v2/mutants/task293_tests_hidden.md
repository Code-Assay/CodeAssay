# task293 / tests_hidden: 14 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     """Standard Bloom filter with double hashing over SHA-256."""
 
     def __init__(self, capacity: int, error_rate: float) -> None:
-        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
+        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 1:
             raise ValueError("capacity must be an int >= 1")
         if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     """Standard Bloom filter with double hashing over SHA-256."""
 
     def __init__(self, capacity: int, error_rate: float) -> None:
-        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
+        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 2:
             raise ValueError("capacity must be an int >= 1")
         if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
```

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

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
-        self._k = max(1, round(self._m / capacity * math.log(2)))
+        self._k = max(2, round(self._m / capacity * math.log(2)))
         self._bits = bytearray(math.ceil(self._m / 8))
         self.count = 0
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

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
     def _positions(self, item) -> list:
         digest = hashlib.sha256(str(item).encode("utf-8")).digest()
-        h1 = int.from_bytes(digest[:8], "big")
+        h1 = int.from_bytes(digest[:9], "big")
         h2 = int.from_bytes(digest[8:16], "big")
         return [(h1 + i * h2) % self._m for i in range(self._k)]
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     def _positions(self, item) -> list:
         digest = hashlib.sha256(str(item).encode("utf-8")).digest()
         h1 = int.from_bytes(digest[:8], "big")
-        h2 = int.from_bytes(digest[8:16], "big")
+        h2 = int.from_bytes(digest[9:16], "big")
         return [(h1 + i * h2) % self._m for i in range(self._k)]
 
     def add(self, item) -> None:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     def _positions(self, item) -> list:
         digest = hashlib.sha256(str(item).encode("utf-8")).digest()
         h1 = int.from_bytes(digest[:8], "big")
-        h2 = int.from_bytes(digest[8:16], "big")
+        h2 = int.from_bytes(digest[8:17], "big")
         return [(h1 + i * h2) % self._m for i in range(self._k)]
 
     def add(self, item) -> None:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         digest = hashlib.sha256(str(item).encode("utf-8")).digest()
         h1 = int.from_bytes(digest[:8], "big")
         h2 = int.from_bytes(digest[8:16], "big")
-        return [(h1 + i * h2) % self._m for i in range(self._k)]
+        return [(h1 - i * h2) % self._m for i in range(self._k)]
 
     def add(self, item) -> None:
         for pos in self._positions(item):
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         return all(self._bits[pos // 8] & (1 << (pos % 8)) for pos in self._positions(item))
 
     def union(self, other: "BloomFilter") -> "BloomFilter":
-        if self._m != other._m or self._k != other._k:
+        if self._m != other._m and self._k != other._k:
             raise ValueError("filters must have the same m and k")
         merged = BloomFilter.__new__(BloomFilter)
         merged._m, merged._k = self._m, self._k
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
