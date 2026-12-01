# task203 / tests_hidden: 3 surviving mutants

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,6 @@
             lines.append(footer)
         return "\n".join(lines)
 
-    @abstractmethod
     def header(self, columns: list[str]) -> str:
         """Return the first line of the report."""
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,6 @@
     def header(self, columns: list[str]) -> str:
         """Return the first line of the report."""
 
-    @abstractmethod
     def format_row(self, row: dict, columns: list[str]) -> str:
         """Return one line for a row."""
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,6 @@
     def format_row(self, row: dict, columns: list[str]) -> str:
         """Return one line for a row."""
 
-    @abstractmethod
     def footer(self, count: int) -> Optional[str]:
         """Return the last line, or None to omit it."""
```
