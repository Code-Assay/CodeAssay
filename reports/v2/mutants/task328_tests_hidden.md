# task328 / tests_hidden: 13 surviving mutants

## mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _words(text: str, name: str) -> list[str]:
     if not isinstance(text, str):
-        raise TypeError(f"{name} must be str")
+        raise TypeError(f"XX{name} must be strXX")
     words = text.split(".")
     if any(word == "" for word in words):
         raise ValueError(f"{name} has an empty word: {text!r}")
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
     if not isinstance(text, str):
         raise TypeError(f"{name} must be str")
     words = text.split(".")
-    if any(word == "" for word in words):
+    if any(word == "XXXX" for word in words):
         raise ValueError(f"{name} has an empty word: {text!r}")
     return words
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         raise TypeError(f"{name} must be str")
     words = text.split(".")
     if any(word == "" for word in words):
-        raise ValueError(f"{name} has an empty word: {text!r}")
+        raise ValueError(f"XX{name} has an empty word: {text!r}XX")
     return words
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 
 def _pattern_words(pattern: str) -> list[str]:
-    words = _words(pattern, "pattern")
+    words = _words(pattern, "XXpatternXX")
     if "#" in words[:-1]:
         raise ValueError("'#' may appear only as the last word")
     return words
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def _pattern_words(pattern: str) -> list[str]:
     words = _words(pattern, "pattern")
-    if "#" in words[:-1]:
+    if "XX#XX" in words[:-1]:
         raise ValueError("'#' may appear only as the last word")
     return words
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 def _pattern_words(pattern: str) -> list[str]:
     words = _words(pattern, "pattern")
-    if "#" in words[:-1]:
+    if "#" in words[:-2]:
         raise ValueError("'#' may appear only as the last word")
     return words
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 def _pattern_words(pattern: str) -> list[str]:
     words = _words(pattern, "pattern")
     if "#" in words[:-1]:
-        raise ValueError("'#' may appear only as the last word")
+        raise ValueError("XX'#' may appear only as the last wordXX")
     return words
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 def matches(pattern: str, topic: str) -> bool:
     pwords = _pattern_words(pattern)
-    twords = _words(topic, "topic")
+    twords = _words(topic, "XXtopicXX")
     if pwords[-1] == "#":
         pwords = pwords[:-1]
         if len(twords) <= len(pwords):
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 class TopicBus:
     def __init__(self) -> None:
         self._subscriptions: dict[int, tuple[str, Callable[[str, Any], Any]]] = {}
-        self._next_id = 1
+        self._next_id = 2
         self.errors: list[tuple[int, Exception]] = []
 
     def subscribe(self, pattern: str, handler: Callable[[str, Any], Any]) -> int:
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     def subscribe(self, pattern: str, handler: Callable[[str, Any], Any]) -> int:
         _pattern_words(pattern)
         if not callable(handler):
-            raise TypeError("handler must be callable")
+            raise TypeError("XXhandler must be callableXX")
         subscription_id = self._next_id
         self._next_id += 1
         self._subscriptions[subscription_id] = (pattern, handler)
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         if not callable(handler):
             raise TypeError("handler must be callable")
         subscription_id = self._next_id
-        self._next_id += 1
+        self._next_id -= 1
         self._subscriptions[subscription_id] = (pattern, handler)
         return subscription_id
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         if not callable(handler):
             raise TypeError("handler must be callable")
         subscription_id = self._next_id
-        self._next_id += 1
+        self._next_id += 2
         self._subscriptions[subscription_id] = (pattern, handler)
         return subscription_id
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         return self._subscriptions.pop(subscription_id, None) is not None
 
     def publish(self, topic: str, payload: Any) -> int:
-        _words(topic, "topic")
+        _words(topic, "XXtopicXX")
         called = 0
         for subscription_id, (pattern, handler) in list(self._subscriptions.items()):
             if not matches(pattern, topic):
```
