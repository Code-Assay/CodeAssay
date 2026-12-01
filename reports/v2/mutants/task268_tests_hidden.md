# task268 / tests_hidden: 5 surviving mutants

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
     on_error: str = "skip",
 ) -> tuple[list[dict], list[tuple[int, str]]]:
     if on_error not in ("skip", "raise"):
-        raise ValueError(f"unknown on_error value: {on_error!r}")
+        raise ValueError(f"XXunknown on_error value: {on_error!r}XX")
     regex = re.compile(pattern)
     if not regex.groupindex:
         raise ValueError("pattern has no named groups")
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         raise ValueError(f"unknown on_error value: {on_error!r}")
     regex = re.compile(pattern)
     if not regex.groupindex:
-        raise ValueError("pattern has no named groups")
+        raise ValueError("XXpattern has no named groupsXX")
     types = types or {}
     records: list[dict] = []
     errors: list[tuple[int, str]] = []
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     records: list[dict] = []
     errors: list[tuple[int, str]] = []
     for number, raw in enumerate(lines, start=1):
-        line = raw.rstrip("\r\n")
+        line = raw.rstrip("XX\r\nXX")
         if not line.strip():
             continue
         reason = None
```

## mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                         record[name] = types[name](record[name])
                     except Exception:
                         reason = f"bad value for {name}"
-                        break
+                        continue
         if reason is None:
             records.append(record)
         elif on_error == "raise":
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         if reason is None:
             records.append(record)
         elif on_error == "raise":
-            raise ValueError(f"line {number}: {reason}")
+            raise ValueError(f"XXline {number}: {reason}XX")
         else:
             errors.append((number, reason))
     return records, errors
```
