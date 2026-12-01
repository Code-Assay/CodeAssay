# task399 / tests_hidden: 10 surviving mutants

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _check(lines) -> None:
     if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
-        raise TypeError("inputs must be lists of str")
+        raise TypeError("XXinputs must be lists of strXX")
 
 
 def _changes(base: list, side: list) -> dict:
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 def _changes(base: list, side: list) -> dict:
     """Map (base_start, base_end) of each changed region to the side's replacement lines."""
-    matcher = difflib.SequenceMatcher(None, base, side, autojunk=False)
+    matcher = difflib.SequenceMatcher(None, base, side, autojunk=True)
     return {(i1, i2): side[j1:j2] for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"}
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
 
 def _lookup(changes: dict, seg: tuple, base: list):
     """Return (changed, replacement) for a segment under one side's opcodes."""
-    if seg[0] == seg[1]:
+    if seg[1] == seg[1]:
         # a zero-width segment stands for a pure insertion at that point
         return (True, changes[seg]) if seg in changes else (False, [])
     for (i1, i2), replacement in changes.items():
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         # a zero-width segment stands for a pure insertion at that point
         return (True, changes[seg]) if seg in changes else (False, [])
     for (i1, i2), replacement in changes.items():
-        if i1 < i2 and i1 <= seg[0] and seg[1] <= i2:
+        if i1 <= i2 and i1 <= seg[0] and seg[1] <= i2:
             # a changed region covering this segment: emit its replacement once,
             # on the first sub-segment, and nothing on the later ones
             return True, replacement if seg[0] == i1 else []
```

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
             # a changed region covering this segment: emit its replacement once,
             # on the first sub-segment, and nothing on the later ones
             return True, replacement if seg[0] == i1 else []
-    return False, base[seg[0]:seg[1]]
+    return False, base[seg[1]:seg[1]]
 
 
 def three_way_merge(base: list, ours: list, theirs: list) -> tuple:
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     _check(theirs)
     ours_changes = _changes(base, ours)
     theirs_changes = _changes(base, theirs)
-    inserts = [key for key in list(ours_changes) + list(theirs_changes) if key[0] == key[1]]
+    inserts = [key for key in list(ours_changes) + list(theirs_changes) if key[1] == key[1]]
     segments = _segments(len(base), ours_changes, theirs_changes)
     # pure insertions have zero width; represent them as zero-width segments
     for point in sorted({key[0] for key in inserts}):
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     inserts = [key for key in list(ours_changes) + list(theirs_changes) if key[0] == key[1]]
     segments = _segments(len(base), ours_changes, theirs_changes)
     # pure insertions have zero width; represent them as zero-width segments
-    for point in sorted({key[0] for key in inserts}):
+    for point in sorted({key[1] for key in inserts}):
         segments.append((point, point))
     segments.sort(key=lambda s: (s[0], s[1]))
     merged = []
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     # pure insertions have zero width; represent them as zero-width segments
     for point in sorted({key[0] for key in inserts}):
         segments.append((point, point))
-    segments.sort(key=lambda s: (s[0], s[1]))
+    segments.sort(key=lambda s: (s[1], s[1]))
     merged = []
     conflict = False
     for seg in segments:
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
             merged.extend(o_lines)
         else:
             conflict = True
-            merged.extend(["<<<<<<< ours", *o_lines, "=======", *t_lines, ">>>>>>> theirs"])
+            merged.extend(["<<<<<<< ours", /o_lines, "=======", *t_lines, ">>>>>>> theirs"])
     return merged, conflict
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
             merged.extend(o_lines)
         else:
             conflict = True
-            merged.extend(["<<<<<<< ours", *o_lines, "=======", *t_lines, ">>>>>>> theirs"])
+            merged.extend(["<<<<<<< ours", *o_lines, "=======", /t_lines, ">>>>>>> theirs"])
     return merged, conflict
```
