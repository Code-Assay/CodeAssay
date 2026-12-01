# task361 / tests_hidden: 12 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 
 def matches_pattern(pattern: str, value: str) -> bool:
-    if not isinstance(pattern, str) or not isinstance(value, str):
+    if not isinstance(pattern, str) and not isinstance(value, str):
         raise TypeError("pattern and value must be str")
     pats = _segments(pattern)
     for seg in pats:
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 def matches_pattern(pattern: str, value: str) -> bool:
     if not isinstance(pattern, str) or not isinstance(value, str):
-        raise TypeError("pattern and value must be str")
+        raise TypeError("XXpattern and value must be strXX")
     pats = _segments(pattern)
     for seg in pats:
         if "*" in seg and seg not in ("*", "**"):
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         raise TypeError("pattern and value must be str")
     pats = _segments(pattern)
     for seg in pats:
-        if "*" in seg and seg not in ("*", "**"):
+        if "XX*XX" in seg and seg not in ("*", "**"):
             raise ValueError(f"unsupported wildcard segment: {seg!r}")
     vals = _segments(value)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     pats = _segments(pattern)
     for seg in pats:
         if "*" in seg and seg not in ("*", "**"):
-            raise ValueError(f"unsupported wildcard segment: {seg!r}")
+            raise ValueError(f"XXunsupported wildcard segment: {seg!r}XX")
     vals = _segments(value)
 
     def match(pi: int, vi: int) -> bool:
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
 def _check_pattern(pattern: str) -> None:
     for seg in _segments(pattern):
-        if "*" in seg and seg not in ("*", "**"):
+        if "XX*XX" in seg and seg not in ("*", "**"):
             raise ValueError(f"unsupported wildcard segment: {seg!r}")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 def _check_pattern(pattern: str) -> None:
     for seg in _segments(pattern):
         if "*" in seg and seg not in ("*", "**"):
-            raise ValueError(f"unsupported wildcard segment: {seg!r}")
+            raise ValueError(f"XXunsupported wildcard segment: {seg!r}XX")
 
 
 def _validate(policies: list) -> None:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
 def _validate(policies: list) -> None:
     for rule in policies:
         if not isinstance(rule, dict) or rule.get("effect") not in ("allow", "deny"):
-            raise ValueError("rule must have effect allow or deny")
+            raise ValueError("XXrule must have effect allow or denyXX")
         for key in ("actions", "resources"):
             value = rule.get(key)
             if not isinstance(value, list) or not all(isinstance(p, str) for p in value):
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         for key in ("actions", "resources"):
             value = rule.get(key)
             if not isinstance(value, list) or not all(isinstance(p, str) for p in value):
-                raise ValueError(f"{key} must be a list of str")
+                raise ValueError(f"XX{key} must be a list of strXX")
             for pattern in value:
                 _check_pattern(pattern)
         if "conditions" in rule and not isinstance(rule["conditions"], dict):
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
             for pattern in value:
                 _check_pattern(pattern)
         if "conditions" in rule and not isinstance(rule["conditions"], dict):
-            raise ValueError("conditions must be a dict")
+            raise ValueError("XXconditions must be a dictXX")
 
 
 def explain(policies: list, action: str, resource: str, context: dict) -> list:
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
 
 def explain(policies: list, action: str, resource: str, context: dict) -> list:
-    if not isinstance(action, str) or not isinstance(resource, str):
+    if not isinstance(action, str) and not isinstance(resource, str):
         raise TypeError("action and resource must be str")
     if not isinstance(context, dict):
         raise TypeError("context must be a dict")
```

## mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
 
 def explain(policies: list, action: str, resource: str, context: dict) -> list:
     if not isinstance(action, str) or not isinstance(resource, str):
-        raise TypeError("action and resource must be str")
+        raise TypeError("XXaction and resource must be strXX")
     if not isinstance(context, dict):
         raise TypeError("context must be a dict")
     _validate(policies)
```

## mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
     if not isinstance(action, str) or not isinstance(resource, str):
         raise TypeError("action and resource must be str")
     if not isinstance(context, dict):
-        raise TypeError("context must be a dict")
+        raise TypeError("XXcontext must be a dictXX")
     _validate(policies)
     matched = []
     for index, rule in enumerate(policies):
```
