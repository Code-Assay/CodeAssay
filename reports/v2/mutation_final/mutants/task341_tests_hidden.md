# task341 / tests_hidden: 15 surviving mutants

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
         self.updated = updated
 
     def __repr__(self) -> str:
-        return f"GoldenResult(matched={self.matched}, created={self.created}, updated={self.updated})"
+        return f"XXGoldenResult(matched={self.matched}, created={self.created}, updated={self.updated})XX"
 
 
 def _normalize(text: str) -> str:
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 
 
 def _normalize(text: str) -> str:
-    lines = [line.rstrip(" \t") for line in text.split("\n")]
+    lines = [line.rstrip("XX \tXX") for line in text.split("\n")]
     cleaned = "\n".join(lines)
     if cleaned == "" or cleaned.strip("\n") == "":
         return ""
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 def _normalize(text: str) -> str:
     lines = [line.rstrip(" \t") for line in text.split("\n")]
     cleaned = "\n".join(lines)
-    if cleaned == "" or cleaned.strip("\n") == "":
+    if cleaned == "XXXX" or cleaned.strip("\n") == "":
         return ""
     return cleaned.rstrip("\n") + "\n"
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
 def _normalize(text: str) -> str:
     lines = [line.rstrip(" \t") for line in text.split("\n")]
     cleaned = "\n".join(lines)
-    if cleaned == "" or cleaned.strip("\n") == "":
+    if cleaned == "" or cleaned.strip("XX\nXX") == "":
         return ""
     return cleaned.rstrip("\n") + "\n"
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     lines = [line.rstrip(" \t") for line in text.split("\n")]
     cleaned = "\n".join(lines)
     if cleaned == "" or cleaned.strip("\n") == "":
-        return ""
+        return "XXXX"
     return cleaned.rstrip("\n") + "\n"
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     cleaned = "\n".join(lines)
     if cleaned == "" or cleaned.strip("\n") == "":
         return ""
-    return cleaned.rstrip("\n") + "\n"
+    return cleaned.rstrip("XX\nXX") + "\n"
 
 
 def compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult:
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
 def compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult:
     if not isinstance(actual, str):
-        raise TypeError("actual must be a str")
+        raise TypeError("XXactual must be a strXX")
     wanted = _normalize(actual) if normalize else actual
     if not os.path.exists(golden_path):
         if not update:
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if not os.path.exists(golden_path):
         if not update:
             raise FileNotFoundError(golden_path)
-        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
+        with open(golden_path, "XXwXX", encoding="utf-8", newline="") as fh:
             fh.write(wanted)
         return GoldenResult(True, [], created=True)
     with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if not os.path.exists(golden_path):
         if not update:
             raise FileNotFoundError(golden_path)
-        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
+        with open(golden_path, "w", encoding="XXutf-8XX", newline="") as fh:
             fh.write(wanted)
         return GoldenResult(True, [], created=True)
     with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if not os.path.exists(golden_path):
         if not update:
             raise FileNotFoundError(golden_path)
-        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
+        with open(golden_path, "w", encoding="utf-8", newline="XXXX") as fh:
             fh.write(wanted)
         return GoldenResult(True, [], created=True)
     with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
             raise FileNotFoundError(golden_path)
         with open(golden_path, "w", encoding="utf-8", newline="") as fh:
             fh.write(wanted)
-        return GoldenResult(True, [], created=True)
+        return GoldenResult(False, [], created=True)
     with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
         golden = fh.read()
     if normalize:
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
             raise FileNotFoundError(golden_path)
         with open(golden_path, "w", encoding="utf-8", newline="") as fh:
             fh.write(wanted)
-        return GoldenResult(True, [], created=True)
+        return GoldenResult(True, [], created=False)
     with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
         golden = fh.read()
     if normalize:
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
     if golden == wanted:
         return GoldenResult(True, [])
     diff = list(difflib.unified_diff(golden.splitlines(), wanted.splitlines(),
-                                     fromfile="golden", tofile="actual", lineterm=""))
+                                     fromfile="golden", tofile="actual", lineterm="XXXX"))
     if update:
         with open(golden_path, "w", encoding="utf-8", newline="") as fh:
             fh.write(wanted)
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     return GoldenResult(False, diff)
 
 
-def assert_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> None:
+def assert_golden(actual: str, golden_path: str, update: bool = True, normalize: bool = True) -> None:
     result = compare_golden(actual, golden_path, update, normalize)
     if not result.matched:
         raise AssertionError("\n".join(result.diff))
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,6 +49,6 @@
 def assert_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> None:
     result = compare_golden(actual, golden_path, update, normalize)
     if not result.matched:
-        raise AssertionError("\n".join(result.diff))
+        raise AssertionError("XX\nXX".join(result.diff))
     return None
```
