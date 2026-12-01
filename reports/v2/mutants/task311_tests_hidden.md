# task311 / tests_hidden: 50 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import unicodedata
 
 ESC = "\x1b"
-_ZERO_WIDTH = {"​", "‌", "‍", "﻿"}
+_ZERO_WIDTH = {"XX​XX", "‌", "‍", "﻿"}
 
 
 def strip_ansi(text: str) -> str:
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import unicodedata
 
 ESC = "\x1b"
-_ZERO_WIDTH = {"​", "‌", "‍", "﻿"}
+_ZERO_WIDTH = {"​", "XX‌XX", "‍", "﻿"}
 
 
 def strip_ansi(text: str) -> str:
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import unicodedata
 
 ESC = "\x1b"
-_ZERO_WIDTH = {"​", "‌", "‍", "﻿"}
+_ZERO_WIDTH = {"​", "‌", "XX‍XX", "﻿"}
 
 
 def strip_ansi(text: str) -> str:
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 import unicodedata
 
 ESC = "\x1b"
-_ZERO_WIDTH = {"​", "‌", "‍", "﻿"}
+_ZERO_WIDTH = {"​", "‌", "‍", "XX﻿XX"}
 
 
 def strip_ansi(text: str) -> str:
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def strip_ansi(text: str) -> str:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     out = []
     i = 0
     n = len(text)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
             out.append(ch)
             i += 1
             continue
-        nxt = text[i + 1] if i + 1 < n else ""
+        nxt = text[i + 1] if i + 2 < n else ""
         if nxt == "[":
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
             out.append(ch)
             i += 1
             continue
-        nxt = text[i + 1] if i + 1 < n else ""
+        nxt = text[i + 1] if i + 1 < n else "XXXX"
         if nxt == "[":
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
             continue
         nxt = text[i + 1] if i + 1 < n else ""
         if nxt == "[":
-            j = i + 2
+            j = i + 3
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         nxt = text[i + 1] if i + 1 < n else ""
         if nxt == "[":
             j = i + 2
-            while j < n and 0x30 <= ord(text[j]) <= 0x3F:
+            while j < n and 0x30 <= ord(text[j]) < 0x3F:
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         nxt = text[i + 1] if i + 1 < n else ""
         if nxt == "[":
             j = i + 2
-            while j < n and 0x30 <= ord(text[j]) <= 0x3F:
+            while j < n and 0x30 <= ord(text[j]) <= 64:
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
-            while j < n and 0x20 <= ord(text[j]) <= 0x2F:
+            while j < n and 33 <= ord(text[j]) <= 0x2F:
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
-            while j < n and 0x20 <= ord(text[j]) <= 0x2F:
+            while j < n and 0x20 < ord(text[j]) <= 0x2F:
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
-            while j < n and 0x20 <= ord(text[j]) <= 0x2F:
+            while j < n and 0x20 <= ord(text[j]) < 0x2F:
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
-            while j < n and 0x20 <= ord(text[j]) <= 0x2F:
+            while j < n and 0x20 <= ord(text[j]) <= 48:
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
-                j += 1
+                j = 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
             i = j if j <= n else n
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
-                j += 1
+                j -= 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
             i = j if j <= n else n
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
-                j += 1
+                j += 2
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
             i = j if j <= n else n
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
-            if j < n and 0x40 <= ord(text[j]) <= 0x7E:
+            if j < n and 65 <= ord(text[j]) <= 0x7E:
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
-            if j < n and 0x40 <= ord(text[j]) <= 0x7E:
+            if j < n and 0x40 < ord(text[j]) <= 0x7E:
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
```

## mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
-            if j < n and 0x40 <= ord(text[j]) <= 0x7E:
+            if j < n and 0x40 <= ord(text[j]) < 0x7E:
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
```

## mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
-            if j < n and 0x40 <= ord(text[j]) <= 0x7E:
+            if j < n and 0x40 <= ord(text[j]) <= 127:
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
-            i = j if j <= n else n
+            i = j if j < n else n
         elif nxt == "]":
             j = i + 2
             while j < n:
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
-            j = i + 2
+            j = i - 2
             while j < n:
                 if text[j] == "\x07":
                     j += 1
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
-            j = i + 2
+            j = i + 3
             while j < n:
                 if text[j] == "\x07":
                     j += 1
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                 if text[j] == "\x07":
                     j += 1
                     break
-                if text[j] == ESC and j + 1 < n and text[j + 1] == "\\":
+                if text[j] == ESC and j - 1 < n and text[j + 1] == "\\":
                     j += 2
                     break
                 j += 1
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                 if text[j] == "\x07":
                     j += 1
                     break
-                if text[j] == ESC and j + 1 < n and text[j + 1] == "\\":
+                if text[j] == ESC and j + 2 < n and text[j + 1] == "\\":
                     j += 2
                     break
                 j += 1
```

## mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                 if text[j] == "\x07":
                     j += 1
                     break
-                if text[j] == ESC and j + 1 < n and text[j + 1] == "\\":
+                if text[j] == ESC and j + 1 <= n and text[j + 1] == "\\":
                     j += 2
                     break
                 j += 1
```

## mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                 if text[j] == "\x07":
                     j += 1
                     break
-                if text[j] == ESC and j + 1 < n and text[j + 1] == "\\":
+                if text[j] == ESC or j + 1 < n and text[j + 1] == "\\":
                     j += 2
                     break
                 j += 1
```

## mutant 97
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
 
 
 def _char_width(ch: str) -> int:
-    if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "Cf") or unicodedata.combining(ch):
+    if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("XXCcXX", "Cf") or unicodedata.combining(ch):
         return 0
     if unicodedata.east_asian_width(ch) in ("W", "F"):
         return 2
```

## mutant 98
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
 
 
 def _char_width(ch: str) -> int:
-    if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "Cf") or unicodedata.combining(ch):
+    if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "XXCfXX") or unicodedata.combining(ch):
         return 0
     if unicodedata.east_asian_width(ch) in ("W", "F"):
         return 2
```

## mutant 99
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
 
 
 def _char_width(ch: str) -> int:
-    if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "Cf") or unicodedata.combining(ch):
+    if ch in _ZERO_WIDTH and unicodedata.category(ch) in ("Cc", "Cf") or unicodedata.combining(ch):
         return 0
     if unicodedata.east_asian_width(ch) in ("W", "F"):
         return 2
```

## mutant 100
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
 
 def _char_width(ch: str) -> int:
     if ch in _ZERO_WIDTH or unicodedata.category(ch) in ("Cc", "Cf") or unicodedata.combining(ch):
-        return 0
+        return 1
     if unicodedata.east_asian_width(ch) in ("W", "F"):
         return 2
     return 1
```

## mutant 108
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
 
 
 def pad_to(text: str, width: int, align: str = "left") -> str:
-    if isinstance(width, bool) or not isinstance(width, int) or width < 0:
+    if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
         raise ValueError("width must be a non-negative int")
     if align not in ("left", "right", "center"):
         raise ValueError(f"unknown align: {align!r}")
```

## mutant 109
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
 
 
 def pad_to(text: str, width: int, align: str = "left") -> str:
-    if isinstance(width, bool) or not isinstance(width, int) or width < 0:
+    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
         raise ValueError("width must be a non-negative int")
     if align not in ("left", "right", "center"):
         raise ValueError(f"unknown align: {align!r}")
```

## mutant 110
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
 
 
 def pad_to(text: str, width: int, align: str = "left") -> str:
-    if isinstance(width, bool) or not isinstance(width, int) or width < 0:
+    if isinstance(width, bool) and not isinstance(width, int) or width < 0:
         raise ValueError("width must be a non-negative int")
     if align not in ("left", "right", "center"):
         raise ValueError(f"unknown align: {align!r}")
```

## mutant 111
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def pad_to(text: str, width: int, align: str = "left") -> str:
     if isinstance(width, bool) or not isinstance(width, int) or width < 0:
-        raise ValueError("width must be a non-negative int")
+        raise ValueError("XXwidth must be a non-negative intXX")
     if align not in ("left", "right", "center"):
         raise ValueError(f"unknown align: {align!r}")
     current = display_width(text)
```

## mutant 115
```diff
--- src/solution.py
+++ src/solution.py
@@ -57,7 +57,7 @@
 def pad_to(text: str, width: int, align: str = "left") -> str:
     if isinstance(width, bool) or not isinstance(width, int) or width < 0:
         raise ValueError("width must be a non-negative int")
-    if align not in ("left", "right", "center"):
+    if align not in ("left", "right", "XXcenterXX"):
         raise ValueError(f"unknown align: {align!r}")
     current = display_width(text)
     if current > width:
```

## mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
     if isinstance(width, bool) or not isinstance(width, int) or width < 0:
         raise ValueError("width must be a non-negative int")
     if align not in ("left", "right", "center"):
-        raise ValueError(f"unknown align: {align!r}")
+        raise ValueError(f"XXunknown align: {align!r}XX")
     current = display_width(text)
     if current > width:
         raise ValueError("text is wider than width")
```

## mutant 118
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
     if align not in ("left", "right", "center"):
         raise ValueError(f"unknown align: {align!r}")
     current = display_width(text)
-    if current > width:
+    if current >= width:
         raise ValueError("text is wider than width")
     pad = width - current
     if align == "left":
```

## mutant 119
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
         raise ValueError(f"unknown align: {align!r}")
     current = display_width(text)
     if current > width:
-        raise ValueError("text is wider than width")
+        raise ValueError("XXtext is wider than widthXX")
     pad = width - current
     if align == "left":
         return text + " " * pad
```
