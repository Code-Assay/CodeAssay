# task204 / tests_hidden: 2 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     size: int
 
     def width(self) -> int:
-        wide = unicodedata.east_asian_width(self.char) in ("W", "F")
+        wide = unicodedata.east_asian_width(self.char) in ("W", "XXFXX")
         return self.size * (2 if wide else 1)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
 
     def get(self, char: str, font: str, size: int) -> Glyph:
         if not isinstance(char, str) or len(char) != 1:
-            raise ValueError("char must be exactly one character")
+            raise ValueError("XXchar must be exactly one characterXX")
         key = (char, font, size)
         glyph = self._pool.get(key)
         if glyph is None:
```
