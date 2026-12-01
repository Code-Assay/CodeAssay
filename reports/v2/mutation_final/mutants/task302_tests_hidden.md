# task302 / tests_hidden: 24 surviving mutants

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 
 def format_number(value, decimals: int = 2, thousands: str = ",", decimal_mark: str = ".", negative: str = "minus") -> str:
-    if isinstance(value, bool) or not isinstance(value, (int, float)):
+    if isinstance(value, bool) and not isinstance(value, (int, float)):
         raise TypeError("value must be an int or float")
     if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
         raise ValueError("decimals must be a non-negative int")
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
 
 def format_number(value, decimals: int = 2, thousands: str = ",", decimal_mark: str = ".", negative: str = "minus") -> str:
     if isinstance(value, bool) or not isinstance(value, (int, float)):
-        raise TypeError("value must be an int or float")
+        raise TypeError("XXvalue must be an int or floatXX")
     if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
         raise ValueError("decimals must be a non-negative int")
     if not decimal_mark or thousands == decimal_mark:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if isinstance(value, bool) or not isinstance(value, (int, float)):
         raise TypeError("value must be an int or float")
     if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
-        raise ValueError("decimals must be a non-negative int")
+        raise ValueError("XXdecimals must be a non-negative intXX")
     if not decimal_mark or thousands == decimal_mark:
         raise ValueError("decimal_mark must be non-empty and differ from thousands")
     if negative not in STYLES:
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     if isinstance(decimals, bool) or not isinstance(decimals, int) or decimals < 0:
         raise ValueError("decimals must be a non-negative int")
     if not decimal_mark or thousands == decimal_mark:
-        raise ValueError("decimal_mark must be non-empty and differ from thousands")
+        raise ValueError("XXdecimal_mark must be non-empty and differ from thousandsXX")
     if negative not in STYLES:
         raise ValueError(f"unknown negative style: {negative!r}")
     number = Decimal(str(value))
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     if not decimal_mark or thousands == decimal_mark:
         raise ValueError("decimal_mark must be non-empty and differ from thousands")
     if negative not in STYLES:
-        raise ValueError(f"unknown negative style: {negative!r}")
+        raise ValueError(f"XXunknown negative style: {negative!r}XX")
     number = Decimal(str(value))
     if not number.is_finite():
         raise ValueError("value must be finite")
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         raise ValueError(f"unknown negative style: {negative!r}")
     number = Decimal(str(value))
     if not number.is_finite():
-        raise ValueError("value must be finite")
+        raise ValueError("XXvalue must be finiteXX")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
         ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     number = Decimal(str(value))
     if not number.is_finite():
         raise ValueError("value must be finite")
-    quantum = Decimal(1).scaleb(-decimals)
+    quantum = Decimal(2).scaleb(-decimals)
     with localcontext() as ctx:
         ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("value must be finite")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
-        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
+        ctx.prec = max(ctx.prec, number.adjusted() - decimals + 2, 1)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
     is_negative = rounded < 0
     digits = f"{abs(rounded):f}"
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("value must be finite")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
-        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
+        ctx.prec = max(ctx.prec, number.adjusted() + decimals - 2, 1)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
     is_negative = rounded < 0
     digits = f"{abs(rounded):f}"
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("value must be finite")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
-        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
+        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 3, 1)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
     is_negative = rounded < 0
     digits = f"{abs(rounded):f}"
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("value must be finite")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
-        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
+        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 2)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
     is_negative = rounded < 0
     digits = f"{abs(rounded):f}"
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     digits = f"{abs(rounded):f}"
     int_part, _, frac_part = digits.partition(".")
     groups = []
-    while len(int_part) > 3:
+    while len(int_part) >= 3:
         groups.insert(0, int_part[-3:])
         int_part = int_part[:-3]
     groups.insert(0, int_part)
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     return body + "-"
 
 
-def parse_number(text: str, thousands: str = ",", decimal_mark: str = ".") -> float:
+def parse_number(text: str, thousands: str = ",", decimal_mark: str = "XX.XX") -> float:
     if not isinstance(text, str) or not text.strip():
         raise ValueError("text must be a non-empty str")
     text = text.strip()
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 
 def parse_number(text: str, thousands: str = ",", decimal_mark: str = ".") -> float:
-    if not isinstance(text, str) or not text.strip():
+    if not isinstance(text, str) and not text.strip():
         raise ValueError("text must be a non-empty str")
     text = text.strip()
     negative = False
```

## mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def parse_number(text: str, thousands: str = ",", decimal_mark: str = ".") -> float:
     if not isinstance(text, str) or not text.strip():
-        raise ValueError("text must be a non-empty str")
+        raise ValueError("XXtext must be a non-empty strXX")
     text = text.strip()
     negative = False
     if text.startswith("(") and text.endswith(")"):
```

## mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if not isinstance(text, str) or not text.strip():
         raise ValueError("text must be a non-empty str")
     text = text.strip()
-    negative = False
+    negative = None
     if text.startswith("(") and text.endswith(")"):
         negative, text = True, text[1:-1]
         if text.startswith("-") or text.endswith("-"):
```

## mutant 88
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     negative = False
     if text.startswith("(") and text.endswith(")"):
         negative, text = True, text[1:-1]
-        if text.startswith("-") or text.endswith("-"):
+        if text.startswith("-") or text.endswith("XX-XX"):
             raise ValueError("parentheses and a sign cannot be combined")
     leading = text.startswith("-")
     trailing = text.endswith("-")
```

## mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
     if text.startswith("(") and text.endswith(")"):
         negative, text = True, text[1:-1]
         if text.startswith("-") or text.endswith("-"):
-            raise ValueError("parentheses and a sign cannot be combined")
+            raise ValueError("XXparentheses and a sign cannot be combinedXX")
     leading = text.startswith("-")
     trailing = text.endswith("-")
     if leading and trailing:
```

## mutant 96
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     leading = text.startswith("-")
     trailing = text.endswith("-")
     if leading and trailing:
-        raise ValueError("both a leading and a trailing sign")
+        raise ValueError("XXboth a leading and a trailing signXX")
     if leading:
         negative, text = True, text[1:]
     elif trailing:
```

## mutant 107
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
         negative, text = True, text[:-1]
     if thousands:
         text = text.replace(thousands, "")
-    text = text.replace(decimal_mark, ".", 1)
+    text = text.replace(decimal_mark, ".", 2)
     if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
         raise ValueError("not a number")
     result = float(text)
```

## mutant 114
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
     if thousands:
         text = text.replace(thousands, "")
     text = text.replace(decimal_mark, ".", 1)
-    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
+    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count("XX.XX") > 1 or text == ".":
         raise ValueError("not a number")
     result = float(text)
     return -result if negative else result
```

## mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
     if thousands:
         text = text.replace(thousands, "")
     text = text.replace(decimal_mark, ".", 1)
-    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
+    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 2 or text == ".":
         raise ValueError("not a number")
     result = float(text)
     return -result if negative else result
```

## mutant 118
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
     if thousands:
         text = text.replace(thousands, "")
     text = text.replace(decimal_mark, ".", 1)
-    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
+    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == "XX.XX":
         raise ValueError("not a number")
     result = float(text)
     return -result if negative else result
```

## mutant 120
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         text = text.replace(thousands, "")
     text = text.replace(decimal_mark, ".", 1)
     if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
-        raise ValueError("not a number")
+        raise ValueError("XXnot a numberXX")
     result = float(text)
     return -result if negative else result
```
