# task211 / tests: 5 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
 
     def __init__(self) -> None:
         self._fields: list[tuple[str, list[tuple[str, Any]]]] = []
-        self._rules: list[tuple[str, Any]] | None = None
+        self._rules: list[tuple[str, Any]] & None = None
 
     def field(self, name: str) -> "Validator":
         if not isinstance(name, str) or not name:
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
     def field(self, name: str) -> "Validator":
         if not isinstance(name, str) or not name:
-            raise ValueError("field name must be a non-empty str")
+            raise ValueError("XXfield name must be a non-empty strXX")
         self._rules = []
         self._fields.append((name, self._rules))
         return self
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
     def _add(self, kind: str, arg: Any) -> "Validator":
         if self._rules is None:
-            raise RuntimeError("call field() before adding rules")
+            raise RuntimeError("XXcall field() before adding rulesXX")
         self._rules.append((kind, arg))
         return self
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
 
     def validate(self, data: dict) -> list[str]:
         if not isinstance(data, dict):
-            raise TypeError("data must be a dict")
+            raise TypeError("XXdata must be a dictXX")
         messages: list[str] = []
         for name, rules in self._fields:
             if name not in data:
```

## mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
                     messages.append(f"{name} is required")
                 continue
             for kind, arg in rules:
-                if kind == "required":
+                if kind == "XXrequiredXX":
                     continue
                 msg = self._fails(kind, arg, data[name], name)
                 if msg is not None:
```
