# task383 / tests: 15 surviving mutants

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 
 def _xml_safe(text: str) -> bool:
-    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)
+    return all(ch in "XX\t\n\rXX" or ord(ch) >= 0x20 for ch in text)
 
 
 def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
```

## mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 
 def _xml_safe(text: str) -> bool:
-    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)
+    return all(ch in "\t\n\r" or ord(ch) > 0x20 for ch in text)
 
 
 def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
```

## mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 
 def _xml_safe(text: str) -> bool:
-    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)
+    return all(ch in "\t\n\r" or ord(ch) >= 33 for ch in text)
 
 
 def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
     path = entry.get("path")
     if not isinstance(path, str) or not path.startswith("/") or not _xml_safe(path):
-        raise ValueError(f"path must start with '/' and hold no control characters: {path!r}")
+        raise ValueError(f"XXpath must start with '/' and hold no control characters: {path!r}XX")
     if path in seen:
         raise ValueError(f"duplicate path: {path!r}")
     seen.add(path)
```

## mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     if not isinstance(path, str) or not path.startswith("/") or not _xml_safe(path):
         raise ValueError(f"path must start with '/' and hold no control characters: {path!r}")
     if path in seen:
-        raise ValueError(f"duplicate path: {path!r}")
+        raise ValueError(f"XXduplicate path: {path!r}XX")
     seen.add(path)
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
```

## mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
         if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
-            raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
+            raise ValueError(f"XXlastmod must be YYYY-MM-DD: {lastmod!r}XX")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
     if "changefreq" in entry:
```

## mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         fields.append(("lastmod", lastmod))
     if "changefreq" in entry:
         if entry["changefreq"] not in _CHANGEFREQS:
-            raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
+            raise ValueError(f"XXinvalid changefreq: {entry['changefreq']!r}XX")
         fields.append(("changefreq", entry["changefreq"]))
     if "priority" in entry:
         priority = entry["priority"]
```

## mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     if "priority" in entry:
         priority = entry["priority"]
         if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
-            raise ValueError(f"priority must be between 0.0 and 1.0: {priority!r}")
+            raise ValueError(f"XXpriority must be between 0.0 and 1.0: {priority!r}XX")
         fields.append(("priority", format(priority, ".1f")))
     return fields
```

## mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 def build_sitemap(entries: list[dict], base_url: str) -> str:
     if (not (base_url.startswith("http://") or base_url.startswith("https://")) or base_url.endswith("/")
             or not _xml_safe(base_url)):
-        raise ValueError(f"invalid base_url: {base_url!r}")
+        raise ValueError(f"XXinvalid base_url: {base_url!r}XX")
     if len(entries) > _MAX_ENTRIES:
         raise ValueError("a sitemap may hold at most 50000 entries")
     lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{_NS}">']
```

## mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
             or not _xml_safe(base_url)):
         raise ValueError(f"invalid base_url: {base_url!r}")
     if len(entries) > _MAX_ENTRIES:
-        raise ValueError("a sitemap may hold at most 50000 entries")
+        raise ValueError("XXa sitemap may hold at most 50000 entriesXX")
     lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{_NS}">']
     seen: set[str] = set()
     for entry in entries:
```

## mutant 94
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
     try:
         root = ET.fromstring(xml_text)
     except ET.ParseError as exc:
-        raise ValueError("sitemap is not well-formed XML") from exc
+        raise ValueError("XXsitemap is not well-formed XMLXX") from exc
     if root.tag != f"{{{_NS}}}urlset":
         raise ValueError("root element must be a sitemap urlset")
     result = []
```

## mutant 97
```diff
--- src/solution.py
+++ src/solution.py
@@ -61,7 +61,7 @@
     except ET.ParseError as exc:
         raise ValueError("sitemap is not well-formed XML") from exc
     if root.tag != f"{{{_NS}}}urlset":
-        raise ValueError("root element must be a sitemap urlset")
+        raise ValueError("XXroot element must be a sitemap urlsetXX")
     result = []
     for url in root.findall(f"{{{_NS}}}url"):
         loc = url.find(f"{{{_NS}}}loc")
```

## mutant 103
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
     for url in root.findall(f"{{{_NS}}}url"):
         loc = url.find(f"{{{_NS}}}loc")
         if loc is None:
-            raise ValueError("url element without loc")
+            raise ValueError("XXurl element without locXX")
         item = {"loc": loc.text or ""}
         for name in ("lastmod", "changefreq", "priority"):
             child = url.find(f"{{{_NS}}}{name}")
```

## mutant 105
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
         loc = url.find(f"{{{_NS}}}loc")
         if loc is None:
             raise ValueError("url element without loc")
-        item = {"loc": loc.text or ""}
+        item = {"loc": loc.text or "XXXX"}
         for name in ("lastmod", "changefreq", "priority"):
             child = url.find(f"{{{_NS}}}{name}")
             if child is not None:
```

## mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -71,7 +71,7 @@
         for name in ("lastmod", "changefreq", "priority"):
             child = url.find(f"{{{_NS}}}{name}")
             if child is not None:
-                item[name] = float(child.text) if name == "priority" else (child.text or "")
+                item[name] = float(child.text) if name == "priority" else (child.text or "XXXX")
         result.append(item)
     return result
```
