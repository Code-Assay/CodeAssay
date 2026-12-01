# task200 / tests_hidden: 4 surviving mutants

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class Widget:
     def __init__(self, theme: str, label: str) -> None:
         if label == "":
-            raise ValueError("label must not be empty")
+            raise ValueError("XXlabel must not be emptyXX")
         self.theme = theme
         self.label = label
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
 
 class WidgetFactory:
-    theme = ""
+    theme = "XXXX"
 
     def make_button(self, label: str) -> Button:
         return Button(self.theme, label)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
 
 
 class WidgetFactory:
-    theme = ""
+    theme = None
 
     def make_button(self, label: str) -> Button:
         return Button(self.theme, label)
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,5 +51,5 @@
         return LightFactory()
     if theme == "dark":
         return DarkFactory()
-    raise ValueError(f"unknown theme: {theme!r}")
+    raise ValueError(f"XXunknown theme: {theme!r}XX")
```
