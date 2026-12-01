# task322 / tests_hidden: 13 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 class RuleEngine:
     def __init__(self) -> None:
         self._rules: dict[str, tuple[int, int, Callable[[dict], bool], Callable[[dict], Any]]] = {}
-        self._order = 0
+        self._order = 1
 
     def add_rule(
         self,
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         priority: int = 0,
     ) -> None:
         if not isinstance(name, str):
-            raise TypeError("name must be str")
+            raise TypeError("XXname must be strXX")
         if isinstance(priority, bool) or not isinstance(priority, int):
             raise TypeError("priority must be int")
         if not callable(condition) or not callable(action):
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     ) -> None:
         if not isinstance(name, str):
             raise TypeError("name must be str")
-        if isinstance(priority, bool) or not isinstance(priority, int):
+        if isinstance(priority, bool) and not isinstance(priority, int):
             raise TypeError("priority must be int")
         if not callable(condition) or not callable(action):
             raise TypeError("condition and action must be callable")
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         if not isinstance(name, str):
             raise TypeError("name must be str")
         if isinstance(priority, bool) or not isinstance(priority, int):
-            raise TypeError("priority must be int")
+            raise TypeError("XXpriority must be intXX")
         if not callable(condition) or not callable(action):
             raise TypeError("condition and action must be callable")
         if name in self._rules:
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             raise TypeError("name must be str")
         if isinstance(priority, bool) or not isinstance(priority, int):
             raise TypeError("priority must be int")
-        if not callable(condition) or not callable(action):
+        if not callable(condition) and not callable(action):
             raise TypeError("condition and action must be callable")
         if name in self._rules:
             raise ValueError(f"duplicate rule: {name}")
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         if isinstance(priority, bool) or not isinstance(priority, int):
             raise TypeError("priority must be int")
         if not callable(condition) or not callable(action):
-            raise TypeError("condition and action must be callable")
+            raise TypeError("XXcondition and action must be callableXX")
         if name in self._rules:
             raise ValueError(f"duplicate rule: {name}")
         self._rules[name] = (priority, self._order, condition, action)
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         if not callable(condition) or not callable(action):
             raise TypeError("condition and action must be callable")
         if name in self._rules:
-            raise ValueError(f"duplicate rule: {name}")
+            raise ValueError(f"XXduplicate rule: {name}XX")
         self._rules[name] = (priority, self._order, condition, action)
         self._order += 1
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if name in self._rules:
             raise ValueError(f"duplicate rule: {name}")
         self._rules[name] = (priority, self._order, condition, action)
-        self._order += 1
+        self._order = 1
 
     def remove_rule(self, name: str) -> bool:
         return self._rules.pop(name, None) is not None
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if name in self._rules:
             raise ValueError(f"duplicate rule: {name}")
         self._rules[name] = (priority, self._order, condition, action)
-        self._order += 1
+        self._order += 2
 
     def remove_rule(self, name: str) -> bool:
         return self._rules.pop(name, None) is not None
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         self._order += 1
 
     def remove_rule(self, name: str) -> bool:
-        return self._rules.pop(name, None) is not None
+        return self._rules.pop(name, None) is  None
 
     def _ordered(self) -> list[tuple[str, Callable[[dict], bool], Callable[[dict], Any]]]:
         items = sorted(self._rules.items(), key=lambda item: (-item[1][0], item[1][1]))
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 
     def run(self, facts: dict, mode: str = "first") -> list[tuple[str, Any]]:
         if not isinstance(facts, dict):
-            raise TypeError("facts must be a dict")
+            raise TypeError("XXfacts must be a dictXX")
         if mode not in ("first", "all"):
             raise ValueError(f"unknown mode: {mode!r}")
         results: list[tuple[str, Any]] = []
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         if not isinstance(facts, dict):
             raise TypeError("facts must be a dict")
         if mode not in ("first", "all"):
-            raise ValueError(f"unknown mode: {mode!r}")
+            raise ValueError(f"XXunknown mode: {mode!r}XX")
         results: list[tuple[str, Any]] = []
         for name, condition, action in self._ordered():
             if condition(facts):
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,6 +46,6 @@
 
     def explain(self, facts: dict) -> list[tuple[str, bool]]:
         if not isinstance(facts, dict):
-            raise TypeError("facts must be a dict")
+            raise TypeError("XXfacts must be a dictXX")
         return [(name, bool(condition(facts))) for name, condition, _ in self._ordered()]
```
