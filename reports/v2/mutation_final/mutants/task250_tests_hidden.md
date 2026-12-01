# task250 / tests_hidden: 36 surviving mutants

## mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 from datetime import datetime, timezone
 
-_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
+_DAYS = ["XXMonXX", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
```

## mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 from datetime import datetime, timezone
 
-_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
+_DAYS = ["Mon", "Tue", "XXWedXX", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
```

## mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 from datetime import datetime, timezone
 
-_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
+_DAYS = ["Mon", "Tue", "Wed", "XXThuXX", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
```

## mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 from datetime import datetime, timezone
 
-_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
+_DAYS = ["Mon", "Tue", "Wed", "Thu", "XXFriXX", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
```

## mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 from datetime import datetime, timezone
 
-_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
+_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "XXSatXX", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
```

## mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from datetime import datetime, timezone
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
-_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+_FULL_DAYS = ["XXMondayXX", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from datetime import datetime, timezone
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
-_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+_FULL_DAYS = ["Monday", "XXTuesdayXX", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from datetime import datetime, timezone
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
-_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+_FULL_DAYS = ["Monday", "Tuesday", "XXWednesdayXX", "Thursday", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from datetime import datetime, timezone
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
-_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "XXThursdayXX", "Friday", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from datetime import datetime, timezone
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
-_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "XXFridayXX", "Saturday", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 from datetime import datetime, timezone
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
-_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
+_FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "XXSaturdayXX", "Sunday"]
 _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["XXJanXX", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "XXMarXX", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "XXAprXX", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "XXMayXX", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "XXJunXX", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "XXJulXX", "Aug", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "XXAugXX", "Sep", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "XXSepXX", "Oct", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "XXOctXX", "Nov", "Dec"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
 
 _DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
 _FULL_DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
-_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
+_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "XXDecXX"]
 
 _IMF = re.compile(r"^(\w{3}), (\d{2}) (\w{3}) (\d{4}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
 _RFC850 = re.compile(r"^(\w+), (\d{2})-(\w{3})-(\d{2}) (\d{2}):(\d{2}):(\d{2}) GMT$", re.ASCII)
```

## mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 
 def _build(weekday: str, day: str, month: str, year: int, hh: str, mm: str, ss: str) -> int:
     if month not in _MONTHS:
-        raise ValueError(f"unknown month: {month!r}")
+        raise ValueError(f"XXunknown month: {month!r}XX")
     try:
         dt = datetime(year, _MONTHS.index(month) + 1, int(day), int(hh), int(mm), int(ss), tzinfo=timezone.utc)
     except ValueError as exc:
```

## mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
     try:
         dt = datetime(year, _MONTHS.index(month) + 1, int(day), int(hh), int(mm), int(ss), tzinfo=timezone.utc)
     except ValueError as exc:
-        raise ValueError(f"impossible date: {exc}") from None
+        raise ValueError(f"XXimpossible date: {exc}XX") from None
     expected = _DAYS[dt.weekday()]
     if weekday not in (expected, _FULL_DAYS[dt.weekday()]):
         raise ValueError(f"weekday {weekday!r} does not match the date")
```

## mutant 44
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         raise ValueError(f"impossible date: {exc}") from None
     expected = _DAYS[dt.weekday()]
     if weekday not in (expected, _FULL_DAYS[dt.weekday()]):
-        raise ValueError(f"weekday {weekday!r} does not match the date")
+        raise ValueError(f"XXweekday {weekday!r} does not match the dateXX")
     return calendar.timegm(dt.timetuple())
```

## mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 def parse_http_date(text: str) -> int:
     if not isinstance(text, str):
-        raise TypeError("text must be a str")
+        raise TypeError("XXtext must be a strXX")
     text = text.strip()
     m = _IMF.match(text)
     if m:
```

## mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
     if m:
         wd, day, mon, yy, hh, mm, ss = m.groups()
         if wd not in _FULL_DAYS:
-            raise ValueError("the RFC 850 form needs a full weekday name")
+            raise ValueError("XXthe RFC 850 form needs a full weekday nameXX")
         year = int(yy)
         year += 1900 if year >= 70 else 2000
         return _build(wd, day, mon, year, hh, mm, ss)
```

## mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         if wd not in _FULL_DAYS:
             raise ValueError("the RFC 850 form needs a full weekday name")
         year = int(yy)
-        year += 1900 if year >= 70 else 2000
+        year += 1900 if year > 70 else 2000
         return _build(wd, day, mon, year, hh, mm, ss)
     m = _ASCTIME.match(text)
     if m:
```

## mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         if wd not in _FULL_DAYS:
             raise ValueError("the RFC 850 form needs a full weekday name")
         year = int(yy)
-        year += 1900 if year >= 70 else 2000
+        year += 1900 if year >= 71 else 2000
         return _build(wd, day, mon, year, hh, mm, ss)
     m = _ASCTIME.match(text)
     if m:
```

## mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         if wd not in _FULL_DAYS:
             raise ValueError("the RFC 850 form needs a full weekday name")
         year = int(yy)
-        year += 1900 if year >= 70 else 2000
+        year += 1900 if year >= 70 else 2001
         return _build(wd, day, mon, year, hh, mm, ss)
     m = _ASCTIME.match(text)
     if m:
```

## mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     if m:
         wd, mon, day, hh, mm, ss, year = m.groups()
         return _build(wd, day.strip(), mon, int(year), hh, mm, ss)
-    raise ValueError(f"unrecognized HTTP-date: {text!r}")
+    raise ValueError(f"XXunrecognized HTTP-date: {text!r}XX")
 
 
 def format_http_date(timestamp: int) -> str:
```

## mutant 65
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
 
 
 def format_http_date(timestamp: int) -> str:
-    if not isinstance(timestamp, int) or isinstance(timestamp, bool):
+    if not isinstance(timestamp, int) and isinstance(timestamp, bool):
         raise TypeError("timestamp must be an int")
     if timestamp < 0:
         raise ValueError("timestamp must be non-negative")
```

## mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 
 def format_http_date(timestamp: int) -> str:
     if not isinstance(timestamp, int) or isinstance(timestamp, bool):
-        raise TypeError("timestamp must be an int")
+        raise TypeError("XXtimestamp must be an intXX")
     if timestamp < 0:
         raise ValueError("timestamp must be non-negative")
     try:
```

## mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 def format_http_date(timestamp: int) -> str:
     if not isinstance(timestamp, int) or isinstance(timestamp, bool):
         raise TypeError("timestamp must be an int")
-    if timestamp < 0:
+    if timestamp <= 0:
         raise ValueError("timestamp must be non-negative")
     try:
         dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
```

## mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
 def format_http_date(timestamp: int) -> str:
     if not isinstance(timestamp, int) or isinstance(timestamp, bool):
         raise TypeError("timestamp must be an int")
-    if timestamp < 0:
+    if timestamp < 1:
         raise ValueError("timestamp must be non-negative")
     try:
         dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
```

## mutant 69
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     if not isinstance(timestamp, int) or isinstance(timestamp, bool):
         raise TypeError("timestamp must be an int")
     if timestamp < 0:
-        raise ValueError("timestamp must be non-negative")
+        raise ValueError("XXtimestamp must be non-negativeXX")
     try:
         dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
     except (OverflowError, OSError, ValueError):
```

## mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
     try:
         dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
     except (OverflowError, OSError, ValueError):
-        raise ValueError("timestamp is past the year 9999") from None
+        raise ValueError("XXtimestamp is past the year 9999XX") from None
     return (f"{_DAYS[dt.weekday()]}, {dt.day:02d} {_MONTHS[dt.month - 1]} {dt.year:04d} "
             f"{dt.hour:02d}:{dt.minute:02d}:{dt.second:02d} GMT")
```
