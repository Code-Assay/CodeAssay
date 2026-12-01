# task383 / tests_hidden: 47 surviving mutants

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("XXalwaysXX", "hourly", "daily", "weekly", "monthly", "yearly", "never")
 _MAX_ENTRIES = 50000
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("always", "XXhourlyXX", "daily", "weekly", "monthly", "yearly", "never")
 _MAX_ENTRIES = 50000
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("always", "hourly", "XXdailyXX", "weekly", "monthly", "yearly", "never")
 _MAX_ENTRIES = 50000
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("always", "hourly", "daily", "XXweeklyXX", "monthly", "yearly", "never")
 _MAX_ENTRIES = 50000
```

## mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "XXmonthlyXX", "yearly", "never")
 _MAX_ENTRIES = 50000
```

## mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "XXyearlyXX", "never")
 _MAX_ENTRIES = 50000
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "XXneverXX")
 _MAX_ENTRIES = 50000
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from xml.sax.saxutils import escape
 
 _NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
-_CHANGEFREQS = ("always", "hourly", "daily", "weekly", "monthly", "yearly", "never")
+_CHANGEFREQS = None
 _MAX_ENTRIES = 50000
```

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

## mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
         raise ValueError(f"duplicate path: {path!r}")
     seen.add(path)
     fields: list[tuple[str, str]] = []
-    if "lastmod" in entry:
+    if "XXlastmodXX" in entry:
         lastmod = entry["lastmod"]
         if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
```

## mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     seen.add(path)
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
-        lastmod = entry["lastmod"]
+        lastmod = entry["XXlastmodXX"]
         if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
```

## mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     seen.add(path)
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
-        lastmod = entry["lastmod"]
+        lastmod = None
         if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
```

## mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if  isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) == 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 11 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[5] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] == "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "XX-XX" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[8] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] == "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "XX-XX":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
```

## mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
     fields: list[tuple[str, str]] = []
     if "lastmod" in entry:
         lastmod = entry["lastmod"]
-        if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
+        if not isinstance(lastmod, str) and len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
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

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         if not isinstance(lastmod, str) or len(lastmod) != 10 or lastmod[4] != "-" or lastmod[7] != "-":
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
-        fields.append(("lastmod", lastmod))
+        fields.append(("XXlastmodXX", lastmod))
     if "changefreq" in entry:
         if entry["changefreq"] not in _CHANGEFREQS:
             raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
```

## mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
             raise ValueError(f"lastmod must be YYYY-MM-DD: {lastmod!r}")
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
-    if "changefreq" in entry:
+    if "XXchangefreqXX" in entry:
         if entry["changefreq"] not in _CHANGEFREQS:
             raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
         fields.append(("changefreq", entry["changefreq"]))
```

## mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
     if "changefreq" in entry:
-        if entry["changefreq"] not in _CHANGEFREQS:
+        if entry["XXchangefreqXX"] not in _CHANGEFREQS:
             raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
         fields.append(("changefreq", entry["changefreq"]))
     if "priority" in entry:
```

## mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         date.fromisoformat(lastmod)
         fields.append(("lastmod", lastmod))
     if "changefreq" in entry:
-        if entry["changefreq"] not in _CHANGEFREQS:
+        if entry["changefreq"]  in _CHANGEFREQS:
             raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
         fields.append(("changefreq", entry["changefreq"]))
     if "priority" in entry:
```

## mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         fields.append(("lastmod", lastmod))
     if "changefreq" in entry:
         if entry["changefreq"] not in _CHANGEFREQS:
-            raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
+            raise ValueError(f"invalid changefreq: {entry['XXchangefreqXX']!r}")
         fields.append(("changefreq", entry["changefreq"]))
     if "priority" in entry:
         priority = entry["priority"]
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

## mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if "changefreq" in entry:
         if entry["changefreq"] not in _CHANGEFREQS:
             raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
-        fields.append(("changefreq", entry["changefreq"]))
+        fields.append(("XXchangefreqXX", entry["changefreq"]))
     if "priority" in entry:
         priority = entry["priority"]
         if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
```

## mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if "changefreq" in entry:
         if entry["changefreq"] not in _CHANGEFREQS:
             raise ValueError(f"invalid changefreq: {entry['changefreq']!r}")
-        fields.append(("changefreq", entry["changefreq"]))
+        fields.append(("changefreq", entry["XXchangefreqXX"]))
     if "priority" in entry:
         priority = entry["priority"]
         if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
```

## mutant 62
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         fields.append(("changefreq", entry["changefreq"]))
     if "priority" in entry:
         priority = entry["priority"]
-        if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
+        if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 2.0:
             raise ValueError(f"priority must be between 0.0 and 1.0: {priority!r}")
         fields.append(("priority", format(priority, ".1f")))
     return fields
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         fields.append(("changefreq", entry["changefreq"]))
     if "priority" in entry:
         priority = entry["priority"]
-        if isinstance(priority, bool) or not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
+        if isinstance(priority, bool) and not isinstance(priority, (int, float)) or not 0.0 <= priority <= 1.0:
             raise ValueError(f"priority must be between 0.0 and 1.0: {priority!r}")
         fields.append(("priority", format(priority, ".1f")))
     return fields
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

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 
 
 def build_sitemap(entries: list[dict], base_url: str) -> str:
-    if (not (base_url.startswith("http://") or base_url.startswith("https://")) or base_url.endswith("/")
+    if (not (base_url.startswith("XXhttp://XX") or base_url.startswith("https://")) or base_url.endswith("/")
             or not _xml_safe(base_url)):
         raise ValueError(f"invalid base_url: {base_url!r}")
     if len(entries) > _MAX_ENTRIES:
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
