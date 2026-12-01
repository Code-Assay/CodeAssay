# task304 / tests_hidden: 14 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-_CODES = {}
+_CODES = None
 for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _CODES = {}
-for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
+for _letters, _digit in (("XXBFPVXX", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
 _SEPARATORS = set("HW")
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _CODES = {}
-for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
+for _letters, _digit in (("BFPV", "1"), ("XXCGJKQSXZXX", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
 _SEPARATORS = set("HW")
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _CODES = {}
-for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
+for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("XXDTXX", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
 _SEPARATORS = set("HW")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _CODES = {}
-for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
+for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("XXLXX", "4"), ("MN", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
 _SEPARATORS = set("HW")
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _CODES = {}
-for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
+for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("XXMNXX", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
 _SEPARATORS = set("HW")
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 _CODES = {}
-for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
+for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("XXRXX", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
 _SEPARATORS = set("HW")
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 for _letters, _digit in (("BFPV", "1"), ("CGJKQSXZ", "2"), ("DT", "3"), ("L", "4"), ("MN", "5"), ("R", "6")):
     for _ch in _letters:
         _CODES[_ch] = _digit
-_SEPARATORS = set("HW")
+_SEPARATORS = set("XXHWXX")
 
 
 def soundex(name: str) -> str:
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def soundex(name: str) -> str:
     if not isinstance(name, str):
-        raise TypeError("name must be a str")
+        raise TypeError("XXname must be a strXX")
     letters = [ch.upper() for ch in name if ch.isascii() and ch.isalpha()]
     if not letters:
         raise ValueError("name has no ASCII letters")
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         raise TypeError("name must be a str")
     letters = [ch.upper() for ch in name if ch.isascii() and ch.isalpha()]
     if not letters:
-        raise ValueError("name has no ASCII letters")
+        raise ValueError("XXname has no ASCII lettersXX")
     code = letters[0]
     last_digit = _CODES.get(letters[0])
     for ch in letters[1:]:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         digit = _CODES.get(ch)
         if digit is None:
             if ch not in _SEPARATORS:
-                last_digit = None
+                last_digit = ""
             continue
         if digit != last_digit:
             code += digit
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             continue
         if digit != last_digit:
             code += digit
-            if len(code) == 4:
+            if len(code) == 5:
                 break
         last_digit = digit
     return (code + "000")[:4]
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if digit != last_digit:
             code += digit
             if len(code) == 4:
-                break
+                continue
         last_digit = digit
     return (code + "000")[:4]
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,5 +28,5 @@
 
 
 def same_sound(a: str, b: str) -> bool:
-    return soundex(a) == soundex(b)
+    return soundex(a) != soundex(b)
```
