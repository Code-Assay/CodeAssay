# task313 / tests: 41 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["XXzeroXX", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "XXoneXX", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "XXtwoXX", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "XXthreeXX", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "XXfourXX", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "XXfiveXX", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "XXsixXX", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "XXsevenXX", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "XXeightXX", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,4 +1,4 @@
-UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
+UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "XXnineXX",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
-                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
+                                     "XXtenXX", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
-                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
+                                     "ten", "XXelevenXX", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
-                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
+                                     "ten", "eleven", "twelve", "XXthirteenXX", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
-                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
+                                     "ten", "eleven", "twelve", "thirteen", "XXfourteenXX", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
-                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
+                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "XXfifteenXX", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
-                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
+                                     "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "XXsixteenXX",
                                      "seventeen", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
-                                     "seventeen", "eighteen", "nineteen"])}
+                                     "XXseventeenXX", "eighteen", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,6 +1,6 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
-                                     "seventeen", "eighteen", "nineteen"])}
+                                     "seventeen", "XXeighteenXX", "nineteen"])}
 TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
-TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
+TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "XXthirtyXX", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
-TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
+TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "XXfiftyXX", "sixty", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
-TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
+TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "XXsixtyXX", "seventy", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
-TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
+TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "XXseventyXX", "eighty", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,7 +1,7 @@
 UNITS = {w: i for i, w in enumerate(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
                                      "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
                                      "seventeen", "eighteen", "nineteen"])}
-TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"])}
+TENS = {w: 10 * (i + 2) for i, w in enumerate(["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "XXeightyXX", "ninety"])}
 SCALES = {"thousand": 1_000, "million": 1_000_000, "billion": 1_000_000_000}
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
 def words_to_int(text: str) -> int:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     words = [w for w in text.lower().replace("-", " ").split() if w != "and"]
     if not words:
         raise ValueError("empty text")
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         raise TypeError("text must be a str")
     words = [w for w in text.lower().replace("-", " ").split() if w != "and"]
     if not words:
-        raise ValueError("empty text")
+        raise ValueError("XXempty textXX")
     negative = False
     if words[0] in ("minus", "negative"):
         negative = True
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     words = [w for w in text.lower().replace("-", " ").split() if w != "and"]
     if not words:
         raise ValueError("empty text")
-    negative = False
+    negative = None
     if words[0] in ("minus", "negative"):
         negative = True
         words = words[1:]
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         negative = True
         words = words[1:]
         if not words:
-            raise ValueError("sign without a number")
+            raise ValueError("XXsign without a numberXX")
     if "zero" in words:
         if words != ["zero"]:
             raise ValueError("zero cannot be combined with other words")
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         words = words[1:]
         if not words:
             raise ValueError("sign without a number")
-    if "zero" in words:
+    if "XXzeroXX" in words:
         if words != ["zero"]:
             raise ValueError("zero cannot be combined with other words")
         return 0
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             raise ValueError("sign without a number")
     if "zero" in words:
         if words != ["zero"]:
-            raise ValueError("zero cannot be combined with other words")
+            raise ValueError("XXzero cannot be combined with other wordsXX")
         return 0
     total = 0
     group = 0          # value of the current group below 1000
```

## mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         return 0
     total = 0
     group = 0          # value of the current group below 1000
-    last = None        # kind of the previous word within the group: unit, tens, hundred
+    last = ""        # kind of the previous word within the group: unit, tens, hundred
     last_scale = None  # magnitude of the last scale word
     for word in words:
         if word in UNITS:
```

## mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
         if word in UNITS:
             value = UNITS[word]
             if last == "unit" or (last == "tens" and value >= 10):
-                raise ValueError(f"unexpected number word {word!r}")
+                raise ValueError(f"XXunexpected number word {word!r}XX")
             group += value
             last = "unit"
         elif word in TENS:
```

## mutant 92
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
             group += value
             last = "unit"
         elif word in TENS:
-            if last in ("unit", "tens"):
+            if last in ("XXunitXX", "tens"):
                 raise ValueError(f"unexpected tens word {word!r}")
             group += TENS[word]
             last = "tens"
```

## mutant 94
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             last = "unit"
         elif word in TENS:
             if last in ("unit", "tens"):
-                raise ValueError(f"unexpected tens word {word!r}")
+                raise ValueError(f"XXunexpected tens word {word!r}XX")
             group += TENS[word]
             last = "tens"
         elif word == "hundred":
```

## mutant 102
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             group += TENS[word]
             last = "tens"
         elif word == "hundred":
-            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
+            if last == "XXhundredXX" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
             last = "hundred"
```

## mutant 105
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             group += TENS[word]
             last = "tens"
         elif word == "hundred":
-            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
+            if last == "hundred" or last == "tens" or group > 100 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
             last = "hundred"
```

## mutant 106
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             group += TENS[word]
             last = "tens"
         elif word == "hundred":
-            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
+            if last == "hundred" or last == "tens" or group >= 101 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
             last = "hundred"
```

## mutant 113
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             last = "tens"
         elif word == "hundred":
             if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
-                raise ValueError("misplaced 'hundred'")
+                raise ValueError("XXmisplaced 'hundred'XX")
             group = (group or 1) * 100
             last = "hundred"
         elif word in SCALES:
```

## mutant 119
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
             if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
-            last = "hundred"
+            last = "XXhundredXX"
         elif word in SCALES:
             scale = SCALES[word]
             if last_scale is not None and scale >= last_scale:
```

## mutant 120
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
             if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
-            last = "hundred"
+            last = None
         elif word in SCALES:
             scale = SCALES[word]
             if last_scale is not None and scale >= last_scale:
```

## mutant 126
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
         elif word in SCALES:
             scale = SCALES[word]
             if last_scale is not None and scale >= last_scale:
-                raise ValueError(f"misordered or repeated scale word {word!r}")
+                raise ValueError(f"XXmisordered or repeated scale word {word!r}XX")
             total += (group or 1) * scale
             group, last, last_scale = 0, None, scale
         else:
```
