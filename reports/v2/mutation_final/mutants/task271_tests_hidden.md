# task271 / tests_hidden: 10 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     def __init__(self, path: str, fmt: str):
         self._struct = struct.Struct(fmt)
         if self._struct.size == 0:
-            raise ValueError("fmt must describe a record of at least one byte")
+            raise ValueError("XXfmt must describe a record of at least one byteXX")
         self._fh = open(path, "r+b" if os.path.exists(path) else "w+b")
         size = os.fstat(self._fh.fileno()).st_size
         if size % self._struct.size:
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         size = os.fstat(self._fh.fileno()).st_size
         if size % self._struct.size:
             self._fh.close()
-            raise ValueError("file size is not a multiple of the record size")
+            raise ValueError("XXfile size is not a multiple of the record sizeXX")
         self._count = size // self._struct.size
 
     def _pack(self, values) -> bytes:
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
 
     def _ensure_open(self) -> None:
         if self._fh.closed:
-            raise ValueError("I/O operation on closed file")
+            raise ValueError("XXI/O operation on closed fileXX")
 
     def _check(self, index: int) -> None:
         self._ensure_open()
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
     def _check(self, index: int) -> None:
         self._ensure_open()
-        if not 0 <= index < self._count:
+        if not 0 <= index <= self._count:
             raise IndexError(index)
 
     def _put(self, index: int, data: bytes) -> None:
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
 
     def truncate(self, n: int) -> None:
         self._ensure_open()
-        if n < 0:
+        if n <= 0:
             raise ValueError("n must not be negative")
         if n < self._count:
             self._fh.truncate(n * self._struct.size)
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
 
     def truncate(self, n: int) -> None:
         self._ensure_open()
-        if n < 0:
+        if n < 1:
             raise ValueError("n must not be negative")
         if n < self._count:
             self._fh.truncate(n * self._struct.size)
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
     def truncate(self, n: int) -> None:
         self._ensure_open()
         if n < 0:
-            raise ValueError("n must not be negative")
+            raise ValueError("XXn must not be negativeXX")
         if n < self._count:
             self._fh.truncate(n * self._struct.size)
             self._fh.flush()
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         self._ensure_open()
         if n < 0:
             raise ValueError("n must not be negative")
-        if n < self._count:
+        if n <= self._count:
             self._fh.truncate(n * self._struct.size)
             self._fh.flush()
             self._count = n
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         if n < 0:
             raise ValueError("n must not be negative")
         if n < self._count:
-            self._fh.truncate(n * self._struct.size)
+            self._fh.truncate(n / self._struct.size)
             self._fh.flush()
             self._count = n
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
         if n < self._count:
             self._fh.truncate(n * self._struct.size)
             self._fh.flush()
-            self._count = n
+            self._count = None
 
     def close(self) -> None:
         self._fh.close()
```
