# task317 / tests_hidden: 13 surviving mutants

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 
 
 def _check_int(value: int, name: str) -> None:
-    if isinstance(value, bool) or not isinstance(value, int):
+    if isinstance(value, bool) and not isinstance(value, int):
         raise TypeError(f"{name} must be int")
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _check_int(value: int, name: str) -> None:
     if isinstance(value, bool) or not isinstance(value, int):
-        raise TypeError(f"{name} must be int")
+        raise TypeError(f"XX{name} must be intXX")
 
 
 class TextBuffer:
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         return self._text
 
     def _check_pos(self, pos: int) -> None:
-        _check_int(pos, "pos")
+        _check_int(pos, "XXposXX")
         if pos < 0 or pos > len(self._text):
             raise IndexError("pos out of range")
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
 
     def _check_pos(self, pos: int) -> None:
         _check_int(pos, "pos")
-        if pos < 0 or pos > len(self._text):
+        if pos < 0 and pos > len(self._text):
             raise IndexError("pos out of range")
 
     def insert(self, pos: int, text: str) -> None:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     def _check_pos(self, pos: int) -> None:
         _check_int(pos, "pos")
         if pos < 0 or pos > len(self._text):
-            raise IndexError("pos out of range")
+            raise IndexError("XXpos out of rangeXX")
 
     def insert(self, pos: int, text: str) -> None:
         self._check_pos(pos)
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     def insert(self, pos: int, text: str) -> None:
         self._check_pos(pos)
         if not isinstance(text, str):
-            raise TypeError("text must be str")
+            raise TypeError("XXtext must be strXX")
         if text == "":
             return
         top = self._undo[-1] if self._undo else None
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         self._check_pos(pos)
         if not isinstance(text, str):
             raise TypeError("text must be str")
-        if text == "":
+        if text == "XXXX":
             return
         top = self._undo[-1] if self._undo else None
         if top is not None and top.insert and pos == top.pos + len(top.text):
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
 
     def delete(self, pos: int, length: int) -> None:
         self._check_pos(pos)
-        _check_int(length, "length")
+        _check_int(length, "XXlengthXX")
         if length < 0:
             raise ValueError("length must be >= 0")
         if pos + length > len(self._text):
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
     def delete(self, pos: int, length: int) -> None:
         self._check_pos(pos)
         _check_int(length, "length")
-        if length < 0:
+        if length <= 0:
             raise ValueError("length must be >= 0")
         if pos + length > len(self._text):
             raise IndexError("delete past end")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
     def delete(self, pos: int, length: int) -> None:
         self._check_pos(pos)
         _check_int(length, "length")
-        if length < 0:
+        if length < 1:
             raise ValueError("length must be >= 0")
         if pos + length > len(self._text):
             raise IndexError("delete past end")
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -53,7 +53,7 @@
         self._check_pos(pos)
         _check_int(length, "length")
         if length < 0:
-            raise ValueError("length must be >= 0")
+            raise ValueError("XXlength must be >= 0XX")
         if pos + length > len(self._text):
             raise IndexError("delete past end")
         if length == 0:
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         _check_int(length, "length")
         if length < 0:
             raise ValueError("length must be >= 0")
-        if pos + length > len(self._text):
+        if pos - length > len(self._text):
             raise IndexError("delete past end")
         if length == 0:
             return
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
         if length < 0:
             raise ValueError("length must be >= 0")
         if pos + length > len(self._text):
-            raise IndexError("delete past end")
+            raise IndexError("XXdelete past endXX")
         if length == 0:
             return
         command = _Command(pos, self._text[pos : pos + length], False)
```
