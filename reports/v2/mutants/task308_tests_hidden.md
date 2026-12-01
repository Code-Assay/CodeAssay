# task308 / tests_hidden: 18 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 def _pairs(brackets: str) -> tuple:
     if len(brackets) % 2:
-        raise ValueError("brackets must have an even length")
+        raise ValueError("XXbrackets must have an even lengthXX")
     opening = {brackets[i]: brackets[i + 1] for i in range(0, len(brackets), 2)}
     closing = set(brackets[1::2])
     return opening, closing
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
     return opening, closing
 
 
-def depth_profile(text: str, brackets: str = "()[]{}") -> list:
+def depth_profile(text: str, brackets: str = "XX()[]{}XX") -> list:
     opening, closing = _pairs(brackets)
     stack: list = []
     profile = []
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
             stack.append(opening[ch])
         elif ch in closing:
             if not stack or stack[-1] != ch:
-                raise ValueError(f"unexpected closing bracket {ch!r}")
+                raise ValueError(f"XXunexpected closing bracket {ch!r}XX")
             stack.pop()
         profile.append(len(stack))
     if stack:
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             stack.pop()
         profile.append(len(stack))
     if stack:
-        raise ValueError("unclosed bracket")
+        raise ValueError("XXunclosed bracketXX")
     return profile
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     return profile
 
 
-def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "\"'") -> list:
+def split_outside(text: str, sep: str = ",", brackets: str = "XX()[]{}XX", quotes: str = "\"'") -> list:
     opening, closing = _pairs(brackets)
     if not sep:
         raise ValueError("sep must not be empty")
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     return profile
 
 
-def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "\"'") -> list:
+def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "XX\"'XX") -> list:
     opening, closing = _pairs(brackets)
     if not sep:
         raise ValueError("sep must not be empty")
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 def split_outside(text: str, sep: str = ",", brackets: str = "()[]{}", quotes: str = "\"'") -> list:
     opening, closing = _pairs(brackets)
     if not sep:
-        raise ValueError("sep must not be empty")
+        raise ValueError("XXsep must not be emptyXX")
     if any(ch in brackets or ch in quotes for ch in sep):
         raise ValueError("sep must not be a bracket or quote character")
     if set(brackets) & set(quotes):
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
     opening, closing = _pairs(brackets)
     if not sep:
         raise ValueError("sep must not be empty")
-    if any(ch in brackets or ch in quotes for ch in sep):
+    if any(ch in brackets and ch in quotes for ch in sep):
         raise ValueError("sep must not be a bracket or quote character")
     if set(brackets) & set(quotes):
         raise ValueError("a character cannot be both a bracket and a quote")
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if not sep:
         raise ValueError("sep must not be empty")
     if any(ch in brackets or ch in quotes for ch in sep):
-        raise ValueError("sep must not be a bracket or quote character")
+        raise ValueError("XXsep must not be a bracket or quote characterXX")
     if set(brackets) & set(quotes):
         raise ValueError("a character cannot be both a bracket and a quote")
     parts = []
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     if any(ch in brackets or ch in quotes for ch in sep):
         raise ValueError("sep must not be a bracket or quote character")
     if set(brackets) & set(quotes):
-        raise ValueError("a character cannot be both a bracket and a quote")
+        raise ValueError("XXa character cannot be both a bracket and a quoteXX")
     parts = []
     buf: list = []
     stack: list = []
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     parts = []
     buf: list = []
     stack: list = []
-    quote = None
+    quote = ""
     i = 0
     n = len(text)
     while i < n:
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     while i < n:
         ch = text[i]
         if quote:
-            if ch == "\\" and i + 1 < n:
+            if ch == "\\" and i - 1 < n:
                 buf.append(text[i:i + 2])
                 i += 2
                 continue
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     while i < n:
         ch = text[i]
         if quote:
-            if ch == "\\" and i + 1 < n:
+            if ch == "\\" and i + 2 < n:
                 buf.append(text[i:i + 2])
                 i += 2
                 continue
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     while i < n:
         ch = text[i]
         if quote:
-            if ch == "\\" and i + 1 < n:
+            if ch == "\\" and i + 1 <= n:
                 buf.append(text[i:i + 2])
                 i += 2
                 continue
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 i += 2
                 continue
             if ch == quote:
-                quote = None
+                quote = ""
             buf.append(ch)
         elif ch in quotes:
             quote = ch
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
             buf.append(ch)
         elif ch in closing:
             if not stack or stack[-1] != ch:
-                raise ValueError(f"unexpected closing bracket {ch!r}")
+                raise ValueError(f"XXunexpected closing bracket {ch!r}XX")
             stack.pop()
             buf.append(ch)
         elif not stack and text.startswith(sep, i):
```

## mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
             buf.append(ch)
         i += 1
     if quote:
-        raise ValueError("unterminated quote")
+        raise ValueError("XXunterminated quoteXX")
     if stack:
         raise ValueError("unclosed bracket")
     parts.append("".join(buf).strip())
```

## mutant 81
```diff
--- src/solution.py
+++ src/solution.py
@@ -69,7 +69,7 @@
     if quote:
         raise ValueError("unterminated quote")
     if stack:
-        raise ValueError("unclosed bracket")
+        raise ValueError("XXunclosed bracketXX")
     parts.append("".join(buf).strip())
     return parts
```
