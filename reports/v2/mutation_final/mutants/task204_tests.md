# task204 / tests: 1 surviving mutants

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
