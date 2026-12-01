# Surviving mutants that need author review (tests)

## task200 mutant 22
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

## task201 mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 
 class _Wrapper(Beverage):
-    extra = 0.0
+    extra = 1.0
 
     def __init__(self, beverage: Beverage) -> None:
         if not isinstance(beverage, Beverage):
```

## task201 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 
 class _Wrapper(Beverage):
-    extra = 0.0
+    extra = None
 
     def __init__(self, beverage: Beverage) -> None:
         if not isinstance(beverage, Beverage):
```

## task201 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         return type(self).__name__
 
     def cost(self) -> float:
-        return round(self._inner.cost() + self.extra, 2)
+        return round(self._inner.cost() + self.extra, 3)
 
     def description(self) -> str:
         return f"{self._inner.description()}, {self.name()}"
```

## task203 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,6 @@
             lines.append(footer)
         return "\n".join(lines)
 
-    @abstractmethod
     def header(self, columns: list[str]) -> str:
         """Return the first line of the report."""
```

## task203 mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,6 @@
     def header(self, columns: list[str]) -> str:
         """Return the first line of the report."""
 
-    @abstractmethod
     def format_row(self, row: dict, columns: list[str]) -> str:
         """Return one line for a row."""
```

## task203 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,6 @@
     def format_row(self, row: dict, columns: list[str]) -> str:
         """Return one line for a row."""
 
-    @abstractmethod
     def footer(self, count: int) -> Optional[str]:
         """Return the last line, or None to omit it."""
```

## task207 mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 
 
 class _FieldSpec(Spec):
-    symbol = ""
+    symbol = None
 
     def __init__(self, field: str, value=None) -> None:
         self.field, self.value = field, value
```

## task211 mutant 2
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

## task213 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
 
 def _block(stmts: list[ast.stmt], level: int) -> int:
     """Deepest level reached by the statements of a block placed at `level`."""
-    return max((_stmt(s, level) for s in stmts), default=0)
+    return max((_stmt(s, level) for s in stmts), default=1)
 
 
 def _stmt(node: ast.stmt, level: int) -> int:
```

## task217 mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 
 def _bindings(node: ast.AST) -> list[tuple[int, str, str]]:
-    line = getattr(node, "lineno", 0)
+    line = getattr(node, "lineno", 1)
     if isinstance(node, ast.Assign):
         return [(ln, n, "assign") for t in node.targets for ln, n in _names(t)]
     if isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
```

## task218 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 import ast
 import sys
 
-_ORDER = {"stdlib": 0, "third-party": 1, "local": 2}
+_ORDER = {"stdlib": 0, "third-party": 1, "local": 3}
 
 
 def _entries(tree: ast.Module) -> list[tuple[int, str]]:
```

## task218 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 def import_order_issues(source: str, local_prefixes: tuple[str, ...] = ("src",)) -> list[str]:
     tree = ast.parse(source)
     issues: list[str] = []
-    previous_group: str | None = None
+    previous_group: str & None = None
     last_in_group: dict[str, str] = {}
     seen_non_future = False
     for line, module in _entries(tree):
```

## task218 mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     issues: list[str] = []
     previous_group: str | None = None
     last_in_group: dict[str, str] = {}
-    seen_non_future = False
+    seen_non_future = None
     for line, module in _entries(tree):
         if module == "__future__":
             if seen_non_future:
```

## task221 mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         lines = _executable_lines(func)
         total = len(lines)
         covered = len(lines & set(executed_lines))
-        ratio = round(covered / total, 3) if total else 1.0
+        ratio = round(covered / total, 3) if total else 2.0
         if ratio < threshold:
             gaps.append({
                 "name": name,
```

## task225 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             return
         with open(path, "r", encoding="utf-8") as fh:
             for number, line in enumerate(fh, start=1):
-                self._lines += 1
+                self._lines = 1
                 try:
                     record = json.loads(line)
                 except ValueError:
```

## task225 mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             return
         with open(path, "r", encoding="utf-8") as fh:
             for number, line in enumerate(fh, start=1):
-                self._lines += 1
+                self._lines -= 1
                 try:
                     record = json.loads(line)
                 except ValueError:
```

## task225 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             return
         with open(path, "r", encoding="utf-8") as fh:
             for number, line in enumerate(fh, start=1):
-                self._lines += 1
+                self._lines += 2
                 try:
                     record = json.loads(line)
                 except ValueError:
```

## task227 mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self.remove(doc_id)
         counts = {}
         for token in _tokens(text):
-            counts[token] = counts.get(token, 0) + 1
+            counts[token] = counts.get(token, 1) + 1
         self._docs[doc_id] = counts
         for token, count in counts.items():
             self._postings.setdefault(token, {})[doc_id] = count
```

## task227 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self.remove(doc_id)
         counts = {}
         for token in _tokens(text):
-            counts[token] = counts.get(token, 0) + 1
+            counts[token] = counts.get(token, 0) + 2
         self._docs[doc_id] = counts
         for token, count in counts.items():
             self._postings.setdefault(token, {})[doc_id] = count
```

## task229 mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     sql = f"INSERT INTO {table_sql} ({column_sql}) VALUES ({placeholders})"
     result = {"inserted": 0, "failed": []}
 
-    started = not conn.in_transaction
+    started = None
     if started:
         conn.execute("BEGIN")
     conn.execute("SAVEPOINT batch_outer")
```

## task230 mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         if not isinstance(changes, dict) or not changes:
             raise ValueError("changes must be a non-empty dict")
         assignments = ", ".join(f"{_ident(name)} = ?" for name in changes)
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT rowcache_update")
         cur = self._conn.execute(
             f"UPDATE {self._table} SET {assignments} WHERE id = ?",
```

## task231 mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
     if keep not in ("max_id", "min_id"):
         raise ValueError(f"unknown keep mode: {keep!r}")
 
-    started = not conn.in_transaction
+    started = None
     if started:
         conn.execute("BEGIN")
     else:
```

## task232 mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 
 def _name(piece: str) -> str:
-    return piece.split("=", 1)[0]
+    return piece.split("=", 2)[0]
 
 
 def _signature(path: str, pieces: list, expires: str, secret: bytes) -> str:
```

## task232 mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
     except ValueError:
         return False
     pieces = _pieces(parts.query)
-    expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
+    expires_values = [p.split("=", 2)[1] for p in pieces if "=" in p and _name(p) == "expires"]
     sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
     if len(expires_values) != 1 or len(sig_values) != 1:
         return False
```

## task232 mutant 54
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         return False
     pieces = _pieces(parts.query)
     expires_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "expires"]
-    sig_values = [p.split("=", 1)[1] for p in pieces if "=" in p and _name(p) == "sig"]
+    sig_values = [p.split("=", 2)[1] for p in pieces if "=" in p and _name(p) == "sig"]
     if len(expires_values) != 1 or len(sig_values) != 1:
         return False
     expires = expires_values[0]
```

## task233 mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
 def _parse_line(line: str) -> tuple:
     if ":" not in line:
         raise ValueError("malformed range line: " + line)
-    suffix, count = line.split(":", 1)
+    suffix, count = line.split(":", 2)
     if not count.isdigit() or not count.isascii():
         raise ValueError("malformed count: " + count)
     return suffix.upper(), int(count)
```

## task233 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
         raise ValueError("password must not be empty")
     prefix, suffix = sha1_prefix(password)
     result = 0
-    found = False
+    found = None
     for raw in range_lookup(prefix):
         line = raw.strip()
         if not line:
```

## task234 mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
     lookup = body[:8]
     digest = _hash(key)
     for i, record in enumerate(records):
-        if record.get("prefix") != prefix or record.get("lookup") != lookup:
+        if record.get("prefix") != prefix and record.get("lookup") != lookup:
             continue
         if hmac.compare_digest(digest, str(record.get("hash", ""))):
             return i
```

## task235 mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     if not _B64URL_RE.fullmatch(text):
         raise InvalidTokenError("invalid base64url")
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (+len(text) % 4))
     except ValueError as exc:
         raise InvalidTokenError("invalid base64url") from exc
```

## task236 mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
     def retry_after(self, user: str, now=None) -> float:
         now = self._now(now)
         until = self._lock_until.get(user)
-        if until is None or now >= until:
+        if until is None or now > until:
             return 0.0
         return until - now
```

## task241 mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
     proof = []
     for level in levels[:-1]:
         sibling = index ^ 1
-        side = "L" if sibling < index else "R"
+        side = "L" if sibling <= index else "R"
         proof.append((level[sibling].hex(), side))
         index //= 2
     return proof
```

## task245 mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
     end = body.find(CRLF, pos)
-    if end < 0:
+    if end <= 0:
         raise ValueError("line without CRLF")
     return body[pos:end], end + 2
```

## task245 mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 def _read_line(body: bytes, pos: int) -> tuple[bytes, int]:
     end = body.find(CRLF, pos)
-    if end < 0:
+    if end < 1:
         raise ValueError("line without CRLF")
     return body[pos:end], end + 2
```

## task245 mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     body = bytes(body)
     if not body:
         raise ValueError("empty body")
-    pos = 0
+    pos = None
     out = bytearray()
     while True:
         line, pos = _read_line(body, pos)
```

## task245 mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
     out = bytearray()
     while True:
         line, pos = _read_line(body, pos)
-        size_text = line.split(b";", 1)[0].strip()
+        size_text = line.split(b";", 2)[0].strip()
         if not size_text or any(c not in b"0123456789abcdefABCDEF" for c in size_text):
             raise ValueError(f"invalid chunk size: {size_text!r}")
         size = int(size_text, 16)
```

## task246 mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
 def _expression(body: str, variables: dict) -> str:
     if body == "":
         raise ValueError("empty expression")
-    op = ""
+    op = None
     if body[0] in "+?":
         op, body = body[0], body[1:]
     elif not body[0].isalnum() and body[0] != "_":
```

## task246 mutant 84
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         ch = template[i]
         if ch == "{":
             close = template.find("}", i)
-            if close < 0:
+            if close <= 0:
                 raise ValueError("unbalanced '{'")
             out.append(_expression(template[i + 1:close], variables))
             i = close + 1
```

## task246 mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
         ch = template[i]
         if ch == "{":
             close = template.find("}", i)
-            if close < 0:
+            if close < 1:
                 raise ValueError("unbalanced '{'")
             out.append(_expression(template[i + 1:close], variables))
             i = close + 1
```

## task247 mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         elif ch == "<" and not quoted:
             angle = True
         elif ch == ">" and not quoted:
-            angle = False
+            angle = None
         if ch == sep and not quoted and not angle:
             parts.append("".join(buf))
             buf = []
```

## task248 mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         ch = text[i]
         if ch == "%":
             pair = text[i + 1:i + 3]
-            if len(pair) != 2 or pair[0] not in _HEX or pair[1] not in _HEX:
+            if len(pair) != 2 or pair[1] not in _HEX or pair[1] not in _HEX:
                 raise ValueError(f"bad percent escape at {i}")
             raw.append(int(pair, 16))
             i += 3
```

## task249 mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise TypeError("address must be a str")
     if any(ch in text for ch in "[]%/"):
         raise ValueError("zone, prefix, or brackets are not allowed")
-    if text.count("::") > 1:
+    if text.count("::") > 2:
         raise ValueError("more than one '::'")
     if "::" in text:
         left, right = text.split("::")
```

## task249 mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def normalize_ipv6(text: str) -> str:
     groups = _groups(text)
-    best_start, best_len = -1, 0
+    best_start, best_len = +1, 0
     i = 0
     while i < 8:
         if groups[i] == 0:
```

## task249 mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def normalize_ipv6(text: str) -> str:
     groups = _groups(text)
-    best_start, best_len = -1, 0
+    best_start, best_len = -2, 0
     i = 0
     while i < 8:
         if groups[i] == 0:
```

## task249 mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
 
 def normalize_ipv6(text: str) -> str:
     groups = _groups(text)
-    best_start, best_len = -1, 0
+    best_start, best_len = -1, 1
     i = 0
     while i < 8:
         if groups[i] == 0:
```

## task251 mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     headers: dict[str, str] = {}
     for line in block.split(CRLF):
         if not line:
-            continue
+            break
         name, sep, value = line.decode("latin-1").partition(":")
         if not sep:
             raise ValueError(f"header line without colon: {line!r}")
```

## task251 mutant 77
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
     while True:
         i = body.find(delim, pos)
         if i < 0:
-            return -1, False
+            return +1, False
         if i == 0 or body[i - 2:i] == CRLF:
             after = body[i + len(delim):i + len(delim) + 2]
             if after == b"--":
```

## task251 mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
     while True:
         i = body.find(delim, pos)
         if i < 0:
-            return -1, False
+            return -2, False
         if i == 0 or body[i - 2:i] == CRLF:
             after = body[i + len(delim):i + len(delim) + 2]
             if after == b"--":
```

## task251 mutant 97
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
                 return i, True
             if after == CRLF:
                 return i, False
-        pos = i + 1
+        pos = i + 2
 
 
 def parse_multipart(body: bytes, boundary: str) -> list[dict]:
```

## task251 mutant 124
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,7 +86,7 @@
     while pos >= 0 and not closing:
         start = pos + len(delim) + 2
         nxt, closing = _next_delimiter(body, delim, start)
-        if nxt < 0:
+        if nxt <= 0:
             break
         parts.append(_part(body[start:nxt - 2]))
         pos = nxt
```

## task251 mutant 125
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,7 +86,7 @@
     while pos >= 0 and not closing:
         start = pos + len(delim) + 2
         nxt, closing = _next_delimiter(body, delim, start)
-        if nxt < 0:
+        if nxt < 1:
             break
         parts.append(_part(body[start:nxt - 2]))
         pos = nxt
```

## task252 mutant 88
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     length = b1 & 0x7F
     pos = 2
     if length == 126:
-        if len(data) < 4:
+        if len(data) <= 4:
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
         if length < 126:
```

## task252 mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     length = b1 & 0x7F
     pos = 2
     if length == 126:
-        if len(data) < 4:
+        if len(data) < 5:
             raise ValueError("truncated extended length")
         length = struct.unpack(">H", data[2:4])[0]
         if length < 126:
```

## task252 mutant 103
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 4
     elif length == 127:
-        if len(data) < 10:
+        if len(data) <= 10:
             raise ValueError("truncated extended length")
         length = struct.unpack(">Q", data[2:10])[0]
         if length < 0x10000:
```

## task252 mutant 104
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 4
     elif length == 127:
-        if len(data) < 10:
+        if len(data) < 11:
             raise ValueError("truncated extended length")
         length = struct.unpack(">Q", data[2:10])[0]
         if length < 0x10000:
```

## task252 mutant 117
```diff
--- src/solution.py
+++ src/solution.py
@@ -65,7 +65,7 @@
             raise ValueError("length uses a longer form than necessary")
         pos = 10
     _check_control(opcode, fin, length)
-    key = b""
+    key = None
     if masked:
         key = data[pos:pos + 4]
         if len(key) < 4:
```

## task252 mutant 119
```diff
--- src/solution.py
+++ src/solution.py
@@ -67,7 +67,7 @@
     _check_control(opcode, fin, length)
     key = b""
     if masked:
-        key = data[pos:pos + 4]
+        key = data[pos:pos + 5]
         if len(key) < 4:
             raise ValueError("truncated mask key")
         pos += 4
```

## task255 mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     if not coros:
         return []
     sem = asyncio.Semaphore(limit)
-    failed = False
+    failed = None
 
     async def run(aw):
         nonlocal failed
```

## task255 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         try:
             async with sem:
                 if failed:
-                    _close(aw)
+                    _close(None)
                     return None
                 return await aw
         except asyncio.CancelledError:
```

## task255 mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
                     return None
                 return await aw
         except asyncio.CancelledError:
-            _close(aw)
+            _close(None)
             raise
         except Exception:
             if cancel_on_error:
```

## task255 mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,6 +41,6 @@
     except BaseException:
         for task in tasks:
             task.cancel()
-        await asyncio.gather(*tasks, return_exceptions=True)
+        await asyncio.gather(*tasks, return_exceptions=False)
         raise
```

## task256 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,6 @@
         lock = threading.Lock()
         state = {"last": None, "result": None}
 
-        @functools.wraps(fn)
         def wrapper(*args, **kwargs):
             with lock:
                 now = clock()
```

## task256 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,6 @@
         lock = threading.Lock()
         state = {"pending": None}
 
-        @functools.wraps(fn)
         def wrapper(*args, **kwargs):
             with lock:
                 state["pending"] = (args, kwargs, clock())
```

## task258 mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         self._lock = threading.Lock()
         self._failures = 0
         self._opened_at = None
-        self._trial_running = False
+        self._trial_running = None
 
     def _state_locked(self):
         if self._opened_at is None:
```

## task258 mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
         with self._lock:
             self._failures = 0
             self._opened_at = None
-            self._trial_running = False
+            self._trial_running = None
 
     def call(self, fn, *args, **kwargs):
         with self._lock:
```

## task258 mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         except BaseException:
             with self._lock:
                 if state == "half_open":
-                    self._trial_running = False
+                    self._trial_running = None
                     self._opened_at = self.clock()
                 else:
                     self._failures += 1
```

## task258 mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
         with self._lock:
             self._failures = 0
             if state == "half_open":
-                self._trial_running = False
+                self._trial_running = None
                 self._opened_at = None
         return result
```

## task259 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
         raise ValueError("factor must be >= 1")
     delays = []
     raw = float(base_delay)  # base_delay * factor ** (i - 1), grown step by step so a cap
-    for attempt in range(1, attempts + 1):  # keeps large attempt counts from overflowing
+    for attempt in range(1, attempts + 2):  # keeps large attempt counts from overflowing
         try:
             value = await fn()
         except retry_on:
```

## task260 mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 class _Call:
     def __init__(self):
         self.done = threading.Event()
-        self.result = None
+        self.result = ""
         self.error = None
```

## task261 mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 def _check_int(value, name):
     if isinstance(value, bool) or not isinstance(value, int):
-        raise TypeError("%s must be an int" % name)
+        raise TypeError("%s must be an int" / name)
 
 
 class PriorityScheduler:
```

## task261 mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         self._lock = threading.Lock()
         self._heap = []
         self._next_id = 1
-        self._started = False
+        self._started = None
 
     def submit(self, priority, fn, *args):
         _check_int(priority, "priority")
```

## task265 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         if max_size < 1:
             raise ValueError("max_size must be >= 1")
         self._factory = factory
-        self._max_size = max_size
+        self._max_size = None
         self._idle = []
         self._in_use = []
         self._closed = False
```

## task265 mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         self._max_size = max_size
         self._idle = []
         self._in_use = []
-        self._closed = False
+        self._closed = None
         self._waiting = 0
         self._permits = asyncio.Semaphore(max_size)
```

## task265 mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
         self._idle = []
         self._in_use = []
         self._closed = False
-        self._waiting = 0
+        self._waiting = 1
         self._permits = asyncio.Semaphore(max_size)
 
     @property
```

## task265 mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             raise RuntimeError("pool is closed")
         if timeout is not None and timeout < 0:
             raise ValueError("timeout must be >= 0")
-        self._waiting += 1
+        self._waiting = 1
         try:
             if timeout is None or not self._permits.locked():
                 await self._permits.acquire()
```

## task265 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
             raise RuntimeError("pool is closed")
         if timeout is not None and timeout < 0:
             raise ValueError("timeout must be >= 0")
-        self._waiting += 1
+        self._waiting += 2
         try:
             if timeout is None or not self._permits.locked():
                 await self._permits.acquire()
```

## task265 mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 except asyncio.TimeoutError:
                     raise TimeoutError("no resource available within %s seconds" % timeout)
         finally:
-            self._waiting -= 1
+            self._waiting = 1
         if self._closed:
             self._permits.release()
             raise RuntimeError("pool is closed")
```

## task265 mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 except asyncio.TimeoutError:
                     raise TimeoutError("no resource available within %s seconds" % timeout)
         finally:
-            self._waiting -= 1
+            self._waiting += 1
         if self._closed:
             self._permits.release()
             raise RuntimeError("pool is closed")
```

## task266 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
                 if entry.is_symlink():
                     continue
                 rel = f"{rel_dir}/{entry.name}" if rel_dir else entry.name
-                if entry.is_dir(follow_symlinks=False):
+                if entry.is_dir(follow_symlinks=True):
                     if not _ignored(ignore, rel, entry.name, True):
                         stack.append(rel)
                 elif entry.is_file(follow_symlinks=False):
```

## task266 mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
                 if entry.is_dir(follow_symlinks=False):
                     if not _ignored(ignore, rel, entry.name, True):
                         stack.append(rel)
-                elif entry.is_file(follow_symlinks=False):
+                elif entry.is_file(follow_symlinks=True):
                     if _ignored(ignore, rel, entry.name, False):
                         continue
                     if any(_match(p, rel) for p in patterns):
```

## task267 mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self.clock = clock
         self.pid_alive = pid_alive if pid_alive is not None else _default_pid_alive
         self.locked = False
-        self._content = None
+        self._content = ""
 
     def _try_create(self) -> bool:
         try:
```

## task267 mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     def _is_stale(self) -> bool:
         try:
             with open(self.path) as fh:
-                pid_text, time_text, rest = fh.read().split("\n", 2)
+                pid_text, time_text, rest = fh.read().split("\n", 3)
             if rest != "":
                 return True
             pid, stamp = int(pid_text), float(time_text)
```

## task267 mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         if self.locked:
             return True
         deadline = self.clock() + timeout
-        cleared = False
+        cleared = None
         while True:
             if self._try_create():
                 self.locked = True
```

## task267 mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
                 self.locked = True
                 return True
             if not cleared and self._is_stale():
-                cleared = True
+                cleared = False
                 with contextlib.suppress(FileNotFoundError):
                     os.remove(self.path)
                 continue
```

## task267 mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -55,7 +55,7 @@
                 self.locked = True
                 return True
             if not cleared and self._is_stale():
-                cleared = True
+                cleared = None
                 with contextlib.suppress(FileNotFoundError):
                     os.remove(self.path)
                 continue
```

## task269 mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         for entry in entries:
             if entry.name.startswith(".") and not show_hidden:
                 continue
-            (dirs if entry.is_dir(follow_symlinks=False) else files).append(entry)
+            (dirs if entry.is_dir(follow_symlinks=True) else files).append(entry)
     key = lambda e: (e.name.lower(), e.name)
     return sorted(dirs, key=key) + sorted(files, key=key)
```

## task269 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 def _label(entry) -> str:
     if entry.is_symlink():
         return f"{entry.name} -> {os.readlink(entry.path)}"
-    if entry.is_dir(follow_symlinks=False):
+    if entry.is_dir(follow_symlinks=True):
         return entry.name + "/"
     return entry.name
```

## task269 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 def render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str:
     _check(root, max_depth)
     lines = [os.path.basename(os.path.normpath(root))]
-    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 0])
+    _walk(root, 0, max_depth, show_hidden, "", lines, [1, 0])
     return "\n".join(lines)
```

## task269 mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 def render_tree(root: str, max_depth: int | None = None, show_hidden: bool = False) -> str:
     _check(root, max_depth)
     lines = [os.path.basename(os.path.normpath(root))]
-    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 0])
+    _walk(root, 0, max_depth, show_hidden, "", lines, [0, 1])
     return "\n".join(lines)
```

## task271 mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -63,7 +63,7 @@
         self._ensure_open()
         if n < 0:
             raise ValueError("n must not be negative")
-        if n < self._count:
+        if n <= self._count:
             self._fh.truncate(n * self._struct.size)
             self._fh.flush()
             self._count = n
```

## task272 mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -52,7 +52,7 @@
             if not row:
                 continue
             if sample_rows is not None and examined >= sample_rows:
-                break
+                continue
             examined += 1
             for i in range(len(header)):
                 if i >= len(row) or row[i] in null_values:
```

## task273 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def resolve_in_sandbox(root: str, user_path: str) -> str:
-    if not isinstance(root, str) or not isinstance(user_path, str):
+    if not isinstance(root, str) and not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
     if "\x00" in user_path or "\x00" in root:
         raise ValueError("path contains a NUL character")
```

## task273 mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
 def resolve_in_sandbox(root: str, user_path: str) -> str:
     if not isinstance(root, str) or not isinstance(user_path, str):
         raise TypeError("root and user_path must be str")
-    if "\x00" in user_path or "\x00" in root:
+    if "\x00" in user_path and "\x00" in root:
         raise ValueError("path contains a NUL character")
     root_real = os.path.realpath(root)
     relative = user_path.lstrip("/").lstrip(os.sep)
```

## task274 mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
-                continue
+                break
             st = os.stat(full)
             rel = os.path.relpath(full, root).replace(os.sep, "/")
             result[rel] = (st.st_size, st.st_mtime_ns)
```

## task275 mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -10,7 +10,7 @@
 
 
 def _strip_comment(line: str) -> str:
-    quote = None
+    quote = ""
     escaped = False
     for i, ch in enumerate(line):
         if quote:
```

## task275 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
 
 def _strip_comment(line: str) -> str:
     quote = None
-    escaped = False
+    escaped = None
     for i, ch in enumerate(line):
         if quote:
             if escaped:
```

## task275 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     for i, ch in enumerate(line):
         if quote:
             if escaped:
-                escaped = False
+                escaped = None
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## task275 mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
-                quote = None
+                quote = ""
         elif ch in "\"'":
             quote = ch
         elif ch == "#":
```

## task275 mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -42,7 +42,7 @@
         return raw == "true"
     if _INT.match(raw):
         return int(raw.replace("_", ""))
-    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" in raw):
+    if _FLOAT.match(raw) and ("." in raw or "e" in raw or "E" not in raw):
         return float(raw.replace("_", ""))
     raise TomlError(f"line {n}: unrecognized value {raw!r}")
```

## task275 mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
 
 def _split_items(body: str, n: int) -> list:
     """Split an array body on commas that are outside strings."""
-    items, current, quote, escaped = [], [], None, False
+    items, current, quote, escaped = [], [], None, True
     for ch in body:
         if quote:
             current.append(ch)
```

## task275 mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         if quote:
             current.append(ch)
             if escaped:
-                escaped = False
+                escaped = None
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## task275 mutant 94
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
-                quote = None
+                quote = ""
         elif ch in "\"'":
             quote = ch
             current.append(ch)
```

## task275 mutant 104
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
 
 def _closes_array(raw: str) -> bool:
     """True when a ']' appears outside every string in raw."""
-    quote, escaped = None, False
+    quote, escaped = None, True
     for ch in raw:
         if quote:
             if escaped:
```

## task275 mutant 107
```diff
--- src/solution.py
+++ src/solution.py
@@ -79,7 +79,7 @@
     for ch in raw:
         if quote:
             if escaped:
-                escaped = False
+                escaped = None
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
```

## task275 mutant 110
```diff
--- src/solution.py
+++ src/solution.py
@@ -80,7 +80,7 @@
         if quote:
             if escaped:
                 escaped = False
-            elif ch == "\\" and quote == '"':
+            elif ch == "\\" and quote != '"':
                 escaped = True
             elif ch == quote:
                 quote = None
```

## task275 mutant 113
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
             if escaped:
                 escaped = False
             elif ch == "\\" and quote == '"':
-                escaped = True
+                escaped = False
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
```

## task275 mutant 114
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,7 +81,7 @@
             if escaped:
                 escaped = False
             elif ch == "\\" and quote == '"':
-                escaped = True
+                escaped = None
             elif ch == quote:
                 quote = None
         elif ch in "\"'":
```

## task275 mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -83,7 +83,7 @@
             elif ch == "\\" and quote == '"':
                 escaped = True
             elif ch == quote:
-                quote = None
+                quote = ""
         elif ch in "\"'":
             quote = ch
         elif ch == "]":
```

## task277 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         raise ArchiveError("bad magic bytes")
     pos = 4
     while pos < len(data):
-        if pos + 2 > len(data):
+        if pos + 3 > len(data):
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
```

## task277 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
         raise ArchiveError("bad magic bytes")
     pos = 4
     while pos < len(data):
-        if pos + 2 > len(data):
+        if pos + 2 >= len(data):
             raise ArchiveError("truncated archive")
         (name_len,) = struct.unpack(">H", data[pos:pos + 2])
         pos += 2
```

## task278 mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         return []
     if n < warmup:
         return [None] * n
-    result: list[float | None] = [None] * (warmup - 1)
+    result: list[float & None] = [None] * (warmup - 1)
     previous = sum(values[:warmup]) / warmup
     result.append(round(float(previous), 10))
     for x in values[warmup:]:
```

## task279 mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
     def __init__(self) -> None:
         self._n = 0
-        self._mean = 0.0
+        self._mean = 1.0
         self._m2 = 0.0
         self._min = None
         self._max = None
```

## task280 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         col_keys.add(key[1])
         cell = cells.setdefault(key, [])
         if aggfunc == "count":
-            cell.append(1)
+            cell.append(2)
         elif values in record:
             value = record[values]
             if isinstance(value, bool) or not isinstance(value, (int, float)):
```

## task282 mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         return len(self._data)
 
     def to_dense(self) -> list[float]:
-        length = self.size if self.size is not None else (max(self._data, default=-1) + 1)
+        length = self.size if self.size is not None else (max(self._data, default=-2) + 1)
         return [self._data.get(i, 0.0) for i in range(length)]
 
     @classmethod
```

## task282 mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -56,7 +56,7 @@
         size = self.size if self.size is not None else other.size
         if size is not None:
             for v in (self, other):
-                if v.size is None and any(i >= size for i in v._data):
+                if v.size is None and any(i > size for i in v._data):
                     raise IndexError("unsized operand has an index beyond the result size")
         return size
```

## task283 mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
             raise ValueError("NaN is not rankable")
     n = len(values)
     order = sorted(range(n), key=lambda i: (-values[i] if descending else values[i], i))
-    ranks: list = [0] * n
+    ranks: list = [1] * n
     position = 0
     dense = 0
     while position < n:
```

## task283 mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     ranks: list = [0] * n
     position = 0
     dense = 0
-    while position < n:
+    while position <= n:
         end = position
         while end + 1 < n and values[order[end + 1]] == values[order[position]]:
             end += 1
```

## task283 mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         while end + 1 < n and values[order[end + 1]] == values[order[position]]:
             end += 1
         dense += 1
-        for offset, idx in enumerate(order[position:end + 1]):
+        for offset, idx in enumerate(order[position:end + 2]):
             if method == "average":
                 ranks[idx] = (position + 1 + end + 1) / 2
             elif method == "min":
```

## task284 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
     def _rebalance(self) -> None:
         self._prune(self._low, self._dead_low, -1)
-        self._prune(self._high, self._dead_high, 1)
+        self._prune(self._high, self._dead_high, 2)
         if self._low_size > self._high_size + 1:
             heapq.heappush(self._high, -heapq.heappop(self._low))
             self._low_size -= 1
```

## task284 mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             self._high_size -= 1
             self._low_size += 1
         self._prune(self._low, self._dead_low, -1)
-        self._prune(self._high, self._dead_high, 1)
+        self._prune(self._high, self._dead_high, 2)
 
     def add(self, x) -> None:
         self._check(x)
```

## task284 mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     def add(self, x) -> None:
         self._check(x)
         self._prune(self._low, self._dead_low, -1)
-        if not self._low or x <= -self._low[0]:
+        if not self._low or x < -self._low[0]:
             heapq.heappush(self._low, -x)
             self._low_size += 1
         else:
```

## task284 mutant 95
```diff
--- src/solution.py
+++ src/solution.py
@@ -72,7 +72,7 @@
         if self.count == 0:
             raise ValueError("empty stream")
         self._prune(self._low, self._dead_low, -1)
-        self._prune(self._high, self._dead_high, 1)
+        self._prune(self._high, self._dead_high, 2)
         if self._low_size > self._high_size:
             return -self._low[0]
         return (-self._low[0] + self._high[0]) / 2
```

## task285 mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
     return [statistic(rng.choices(sample, k=k)) for _ in range(n_resamples)]
 
 
-def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
+def bootstrap_ci(sample, statistic, n_resamples: int = 1001, confidence: float = 0.95, rng=None):
     if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
```

## task285 mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def bootstrap_ci(sample, statistic, n_resamples: int = 1000, confidence: float = 0.95, rng=None):
-    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
+    if isinstance(confidence, bool) and not isinstance(confidence, (int, float)) or not 0 < confidence < 1:
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
```

## task285 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         raise ValueError("confidence must be strictly between 0 and 1")
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
-    lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
+    lo_rank = max(1, math.ceil(alpha / 3 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## task285 mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     stats = sorted(_resampled(sample, statistic, n_resamples, rng))
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
-    hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
+    hi_rank = max(1, math.ceil((1 - alpha / 3) * n_resamples))
     return stats[lo_rank - 1], stats[hi_rank - 1]
```

## task285 mutant 43
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
-    return stats[lo_rank - 1], stats[hi_rank - 1]
+    return stats[lo_rank - 2], stats[hi_rank - 1]
 
 
 def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
```

## task285 mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     alpha = 1 - confidence
     lo_rank = max(1, math.ceil(alpha / 2 * n_resamples))
     hi_rank = max(1, math.ceil((1 - alpha / 2) * n_resamples))
-    return stats[lo_rank - 1], stats[hi_rank - 1]
+    return stats[lo_rank - 1], stats[hi_rank - 2]
 
 
 def bootstrap_se(sample, statistic, n_resamples: int = 1000, rng=None) -> float:
```

## task286 mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
     _check(values)
     n = len(values)
     order = sorted(range(n), key=lambda i: values[i])
-    ranks = [0.0] * n
+    ranks = [1.0] * n
     i = 0
     while i < n:
         j = i
```

## task286 mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     rx, ry = rank_average(x), rank_average(y)
     n = len(rx)
     mx, my = sum(rx) / n, sum(ry) / n
-    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
+    cov = sum((a + mx) * (b - my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
     if vx == 0 or vy == 0:
```

## task286 mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     rx, ry = rank_average(x), rank_average(y)
     n = len(rx)
     mx, my = sum(rx) / n, sum(ry) / n
-    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
+    cov = sum((a - mx) * (b + my) for a, b in zip(rx, ry))
     vx = sum((a - mx) ** 2 for a in rx)
     vy = sum((b - my) ** 2 for b in ry)
     if vx == 0 or vy == 0:
```

## task287 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
     return best
 
 
-def kmeans(points, k: int, iterations: int = 100, rng=None):
+def kmeans(points, k: int, iterations: int = 101, rng=None):
     _check_points(points)
     distinct = list(dict.fromkeys(points))
     if isinstance(k, bool) or not isinstance(k, int) or k < 1 or k > len(distinct):
```

## task287 mutant 49
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
-    labels = [-1] * len(points)
+    labels = [+1] * len(points)
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
```

## task287 mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
-    labels = [-1] * len(points)
+    labels = [-2] * len(points)
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
```

## task287 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
         raise ValueError("iterations must be >= 1")
     rng = rng if rng is not None else random.Random(0)
     centroids = [tuple(float(c) for c in p) for p in rng.sample(distinct, k)]
-    labels = [-1] * len(points)
+    labels = None
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
```

## task287 mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
     for _ in range(iterations):
         new_labels = [_nearest(p, centroids) for p in points]
         if new_labels == labels:
-            break
+            continue
         labels = new_labels
         sums = [[0.0, 0.0, 0] for _ in range(k)]
         for p, lab in zip(points, labels):
```

## task288 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
-        if lo >= self.n - 1:
+        if lo > self.n - 1:
             return float(self._sorted[-1])
         frac = p - lo
         if frac == 0:
```

## task288 mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
             raise ValueError("q must be in [0, 1]")
         p = (self.n - 1) * q
         lo = math.floor(p)
-        if lo >= self.n - 1:
+        if lo >= self.n + 1:
             return float(self._sorted[-1])
         frac = p - lo
         if frac == 0:
```

## task290 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
             if isinstance(v, bool) or not isinstance(v, (int, float)):
                 raise TypeError("values must be numbers")
         self._n = len(values)
-        self._size = 1
+        self._size = 2
         while self._size < self._n:
             self._size *= 2
         self._tree = [0] * (2 * self._size)
```

## task290 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
                 raise TypeError("values must be numbers")
         self._n = len(values)
         self._size = 1
-        while self._size < self._n:
+        while self._size <= self._n:
             self._size *= 2
         self._tree = [0] * (2 * self._size)
         self._tree[self._size:self._size + self._n] = values
```

## task290 mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
         self._size = 1
         while self._size < self._n:
             self._size *= 2
-        self._tree = [0] * (2 * self._size)
+        self._tree = [0] * (3 * self._size)
         self._tree[self._size:self._size + self._n] = values
         for i in range(self._size - 1, 0, -1):
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
```

## task290 mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         while self._size < self._n:
             self._size *= 2
         self._tree = [0] * (2 * self._size)
-        self._tree[self._size:self._size + self._n] = values
+        self._tree[self._size:self._size - self._n] = values
         for i in range(self._size - 1, 0, -1):
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
```

## task290 mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
             self._tree[i] = self._tree[2 * i] + self._tree[2 * i + 1]
 
     def _check(self, index: int) -> None:
-        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
+        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index <= self._n:
             raise IndexError("index out of range")
 
     def set(self, index: int, value) -> None:
```

## task290 mutant 66
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 
     def get(self, index: int):
         self._check(index)
-        return self._tree[index + self._size]
+        return self._tree[index - self._size]
 
     def query(self, lo: int, hi: int):
         if lo > hi or lo < 0 or hi > self._n:
```

## task290 mutant 86
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         while lo < hi:
             if lo & 1:
                 total += self._tree[lo]
-                lo += 1
+                lo += 2
             if hi & 1:
                 hi -= 1
                 total += self._tree[hi]
```

## task291 mutant 10
```diff
--- src/solution.py
+++ src/solution.py
@@ -5,7 +5,7 @@
         if isinstance(size, bool) or not isinstance(size, int) or size < 1:
             raise ValueError("size must be an int >= 1")
         self._n = size
-        self._tree = [0] * (size + 1)
+        self._tree = [0] * (size + 2)
         self._values = [0] * size
         self._top = 1
         while self._top * 2 <= size:
```

## task291 mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
         self._n = size
         self._tree = [0] * (size + 1)
         self._values = [0] * size
-        self._top = 1
+        self._top = 2
         while self._top * 2 <= size:
             self._top *= 2
```

## task291 mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         self._tree = [0] * (size + 1)
         self._values = [0] * size
         self._top = 1
-        while self._top * 2 <= size:
+        while self._top / 2 <= size:
             self._top *= 2
 
     def _check(self, index: int) -> None:
```

## task291 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         self._tree = [0] * (size + 1)
         self._values = [0] * size
         self._top = 1
-        while self._top * 2 <= size:
+        while self._top * 2 < size:
             self._top *= 2
 
     def _check(self, index: int) -> None:
```

## task291 mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             self._top *= 2
 
     def _check(self, index: int) -> None:
-        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < self._n:
+        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index <= self._n:
             raise IndexError("index out of range")
 
     def get(self, index: int):
```

## task291 mutant 68
```diff
--- src/solution.py
+++ src/solution.py
@@ -50,7 +50,7 @@
         return self.prefix_sum(self._n - 1)
 
     def lower_bound(self, target) -> int:
-        if target <= 0:
+        if target < 0:
             return 0
         pos = 0
         step = self._top
```

## task291 mutant 85
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,5 +60,5 @@
                 pos = nxt
                 target -= self._tree[nxt]
             step //= 2
-        return pos if pos < self._n else self._n
+        return pos if pos <= self._n else self._n
```

## task292 mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -4,7 +4,7 @@
     def __init__(self) -> None:
         self._heap: list = []      # entries [priority, order, key]
         self._pos: dict = {}       # key -> index in _heap
-        self._counter = 0
+        self._counter = 1
 
     def __len__(self) -> int:
         return len(self._heap)
```

## task292 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         return key in self._pos
 
     def _less(self, i: int, j: int) -> bool:
-        return self._heap[i][:2] < self._heap[j][:2]
+        return self._heap[i][:3] < self._heap[j][:2]
 
     def _swap(self, i: int, j: int) -> None:
         self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
```

## task292 mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         return key in self._pos
 
     def _less(self, i: int, j: int) -> bool:
-        return self._heap[i][:2] < self._heap[j][:2]
+        return self._heap[i][:2] <= self._heap[j][:2]
 
     def _swap(self, i: int, j: int) -> None:
         self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
```

## task292 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         return key in self._pos
 
     def _less(self, i: int, j: int) -> bool:
-        return self._heap[i][:2] < self._heap[j][:2]
+        return self._heap[i][:2] < self._heap[j][:3]
 
     def _swap(self, i: int, j: int) -> None:
         self._heap[i], self._heap[j] = self._heap[j], self._heap[i]
```

## task292 mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
         if key in self._pos:
             raise KeyError(key)
         self._heap.append([priority, self._counter, key])
-        self._counter += 1
+        self._counter += 2
         self._pos[key] = len(self._heap) - 1
         self._sift_up(len(self._heap) - 1)
```

## task293 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     def __init__(self, capacity: int, error_rate: float) -> None:
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
             raise ValueError("capacity must be an int >= 1")
-        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
+        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 <= error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
```

## task293 mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     def __init__(self, capacity: int, error_rate: float) -> None:
         if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
             raise ValueError("capacity must be an int >= 1")
-        if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
+        if isinstance(error_rate, bool) and not isinstance(error_rate, (int, float)) or not 0 < error_rate < 1:
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
```

## task293 mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
             raise ValueError("error_rate must be strictly between 0 and 1")
         self._m = math.ceil(-capacity * math.log(error_rate) / (math.log(2) ** 2))
         self._k = max(1, round(self._m / capacity * math.log(2)))
-        self._bits = bytearray(math.ceil(self._m / 8))
+        self._bits = bytearray(math.ceil(self._m * 8))
         self.count = 0
 
     @property
```

## task294 mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -3,7 +3,7 @@
 
 
 def _point(text: str) -> int:
-    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:4], "big")
+    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:5], "big")
 
 
 class HashRing:
```

## task294 mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         for i in range(self._replicas):
             pos = _point(f"{node}#{i}")
             if pos in self._owner:
-                continue
+                break
             self._owner[pos] = node
             bisect.insort(self._points, pos)
```

## task295 mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     """Return (tails_index, predecessor) for patience sorting."""
     tails = []          # value at the top of each pile
     tails_idx = []      # index in values of that top element
-    prev = [-1] * len(values)
+    prev = [+1] * len(values)
     for i, v in enumerate(values):
         pos = bisect.bisect_left(tails, v) if strict else bisect.bisect_right(tails, v)
         if pos == len(tails):
```

## task295 mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     """Return (tails_index, predecessor) for patience sorting."""
     tails = []          # value at the top of each pile
     tails_idx = []      # index in values of that top element
-    prev = [-1] * len(values)
+    prev = [-2] * len(values)
     for i, v in enumerate(values):
         pos = bisect.bisect_left(tails, v) if strict else bisect.bisect_right(tails, v)
         if pos == len(tails):
```

## task296 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     # best[c] = (value, -weight, chosen index tuple as a negative-lex key) with a plain
     # tuple ordering so that max() applies the tie rules: value up, weight down,
     # earlier indices preferred.
-    empty = (0, 0, ())
+    empty = (0, 1, ())
     best = [empty] * (capacity + 1)
     for i in range(n - 1, -1, -1):
         name, weight, value = items[i]
```

## task296 mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
     # tuple ordering so that max() applies the tie rules: value up, weight down,
     # earlier indices preferred.
     empty = (0, 0, ())
-    best = [empty] * (capacity + 1)
+    best = [empty] * (capacity + 2)
     for i in range(n - 1, -1, -1):
         name, weight, value = items[i]
         if value == 0 or weight > capacity:
```

## task296 mutant 67
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
             if _better(with_item, without):
                 best[c] = with_item
         if weight == 0:
-            for c in range(capacity + 1):
+            for c in range(capacity - 1):
                 base = best[c]
                 best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
```

## task296 mutant 70
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[1] + value, base[1], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## task296 mutant 71
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] - value, base[1], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## task296 mutant 72
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] + value, base[2], (i,) + base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## task296 mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] + value, base[1], (i,) - base[2]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## task296 mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         if weight == 0:
             for c in range(capacity + 1):
                 base = best[c]
-                best[c] = (base[0] + value, base[1], (i,) + base[2]) if i not in base[2] else base
+                best[c] = (base[0] + value, base[1], (i,) + base[3]) if i not in base[2] else base
     value, neg_weight, chosen = best[capacity]
     return value, [items[i][0] for i in sorted(chosen)]
```

## task296 mutant 84
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 
 def _better(a: tuple, b: tuple) -> bool:
     if a[0] != b[0]:
-        return a[0] > b[0]
+        return a[0] >= b[0]
     if a[1] != b[1]:
         return a[1] > b[1]
     return a[2] < b[2]
```

## task296 mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,6 +43,6 @@
     if a[0] != b[0]:
         return a[0] > b[0]
     if a[1] != b[1]:
-        return a[1] > b[1]
+        return a[1] >= b[1]
     return a[2] < b[2]
```

## task296 mutant 93
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,5 +44,5 @@
         return a[0] > b[0]
     if a[1] != b[1]:
         return a[1] > b[1]
-    return a[2] < b[2]
+    return a[2] <= b[2]
```

## task297 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -70,7 +70,7 @@
         current_start = current_end = None
         for pos in range(len(self._order)):
             start, end = self._intervals[self._order[pos]]
-            if current_end is None or start > current_end:
+            if current_end is None or start >= current_end:
                 if current_end is not None:
                     total += current_end - current_start
                 current_start, current_end = start, end
```

## task299 mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
     sa = list(range(n))
     k = 1
     while True:
-        key = lambda i: (rank[i], rank[i + k] if i + k < n else -1)  # noqa: E731
+        key = lambda i: (rank[i], rank[i + k] if i + k < n else -2)  # noqa: E731
         sa.sort(key=key)
         new_rank = [0] * n
         for j in range(1, n):
```

## task299 mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         rank = new_rank
         if rank[sa[-1]] == n - 1:
             break
-        k *= 2
+        k = 2
     return sa
```

## task299 mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     n = len(text)
     if n == 0:
         return []
-    pos = [0] * n
+    pos = [1] * n
     for i, s in enumerate(sa):
         pos[s] = i
     lcp = [0] * n
```

## task299 mutant 63
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             h = 0
             continue
         j = sa[pos[i] - 1]
-        while i + h < n and j + h < n and text[i + h] == text[j + h]:
+        while i - h < n and j + h < n and text[i + h] == text[j + h]:
             h += 1
         lcp[pos[i]] = h
         if h:
```

## task299 mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             h = 0
             continue
         j = sa[pos[i] - 1]
-        while i + h < n and j + h < n and text[i + h] == text[j + h]:
+        while i + h <= n and j + h < n and text[i + h] == text[j + h]:
             h += 1
         lcp[pos[i]] = h
         if h:
```

## task299 mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     _check(text)
     sa = suffix_array(text)
     lcp = lcp_array(text, sa)
-    best_len, best_start = 0, 0
+    best_len, best_start = 0, 1
     for j in range(1, len(sa)):
         start = min(sa[j - 1], sa[j])
         if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
```

## task299 mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     best_len, best_start = 0, 0
     for j in range(1, len(sa)):
         start = min(sa[j - 1], sa[j])
-        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start < best_start):
+        if lcp[j] > best_len or (lcp[j] == best_len and lcp[j] and start <= best_start):
             best_len, best_start = lcp[j], start
     return text[best_start:best_start + best_len]
```

## task300 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
         raise TypeError("text must be a str")
     words: list = []
     buf: list = []
-    in_word = False
+    in_word = None
     i = 0
     n = len(text)
     while i < n:
```

## task300 mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
                 i += 1
         elif ch == "'":
             end = text.find("'", i + 1)
-            if end < 0:
+            if end <= 0:
                 raise ValueError("unterminated single quote")
             buf.append(text[i + 1:end])
             in_word = True
```

## task300 mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
                 i += 1
         elif ch == "'":
             end = text.find("'", i + 1)
-            if end < 0:
+            if end < 1:
                 raise ValueError("unterminated single quote")
             buf.append(text[i + 1:end])
             in_word = True
```

## task301 mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
             i += 2
         elif ch == "`":
             end = text.find("`", i + 1)
-            if end < 0:
+            if end <= 0:
                 out.append("`")
                 i += 1
             else:
```

## task301 mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
             i += 2
         elif ch == "`":
             end = text.find("`", i + 1)
-            if end < 0:
+            if end < 1:
                 out.append("`")
                 i += 1
             else:
```

## task302 mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -15,7 +15,7 @@
     number = Decimal(str(value))
     if not number.is_finite():
         raise ValueError("value must be finite")
-    quantum = Decimal(1).scaleb(-decimals)
+    quantum = Decimal(2).scaleb(-decimals)
     with localcontext() as ctx:
         ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
```

## task302 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("value must be finite")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
-        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
+        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 3, 1)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
     is_negative = rounded < 0
     digits = f"{abs(rounded):f}"
```

## task302 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         raise ValueError("value must be finite")
     quantum = Decimal(1).scaleb(-decimals)
     with localcontext() as ctx:
-        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 1)
+        ctx.prec = max(ctx.prec, number.adjusted() + decimals + 2, 2)
         rounded = number.quantize(quantum, rounding=ROUND_HALF_EVEN)
     is_negative = rounded < 0
     digits = f"{abs(rounded):f}"
```

## task302 mutant 74
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 
 def parse_number(text: str, thousands: str = ",", decimal_mark: str = ".") -> float:
-    if not isinstance(text, str) or not text.strip():
+    if not isinstance(text, str) and not text.strip():
         raise ValueError("text must be a non-empty str")
     text = text.strip()
     negative = False
```

## task302 mutant 78
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if not isinstance(text, str) or not text.strip():
         raise ValueError("text must be a non-empty str")
     text = text.strip()
-    negative = False
+    negative = None
     if text.startswith("(") and text.endswith(")"):
         negative, text = True, text[1:-1]
         if text.startswith("-") or text.endswith("-"):
```

## task302 mutant 107
```diff
--- src/solution.py
+++ src/solution.py
@@ -58,7 +58,7 @@
         negative, text = True, text[:-1]
     if thousands:
         text = text.replace(thousands, "")
-    text = text.replace(decimal_mark, ".", 1)
+    text = text.replace(decimal_mark, ".", 2)
     if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
         raise ValueError("not a number")
     result = float(text)
```

## task302 mutant 116
```diff
--- src/solution.py
+++ src/solution.py
@@ -59,7 +59,7 @@
     if thousands:
         text = text.replace(thousands, "")
     text = text.replace(decimal_mark, ".", 1)
-    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 1 or text == ".":
+    if not text or not all(ch.isdigit() or ch == "." for ch in text) or text.count(".") > 2 or text == ".":
         raise ValueError("not a number")
     result = float(text)
     return -result if negative else result
```

## task303 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     _check(old)
     _check(new)
     n, m = len(old), len(new)
-    table = [[0] * (m + 1) for _ in range(n + 1)]
+    table = [[1] * (m + 1) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
```

## task303 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     _check(old)
     _check(new)
     n, m = len(old), len(new)
-    table = [[0] * (m + 1) for _ in range(n + 1)]
+    table = [[0] * (m + 2) for _ in range(n + 1)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
```

## task303 mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     _check(old)
     _check(new)
     n, m = len(old), len(new)
-    table = [[0] * (m + 1) for _ in range(n + 1)]
+    table = [[0] * (m + 1) for _ in range(n + 2)]
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
```

## task303 mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     for i in range(n - 1, -1, -1):
         for j in range(m - 1, -1, -1):
             if old[i] == new[j]:
-                table[i][j] = table[i + 1][j + 1] + 1
+                table[i][j] = table[i + 1][j + 1] + 2
             else:
                 table[i][j] = max(table[i + 1][j], table[i][j + 1])
     out = []
```

## task303 mutant 89
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
     result = []
     i = 0
     for entry in diff:
-        if not isinstance(entry, str) or len(entry) < 2:
+        if not isinstance(entry, str) and len(entry) < 2:
             raise ValueError("malformed diff entry")
         prefix, line = entry[:2], entry[2:]
         if prefix in ("  ", "- "):
```

## task304 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         digit = _CODES.get(ch)
         if digit is None:
             if ch not in _SEPARATORS:
-                last_digit = None
+                last_digit = ""
             continue
         if digit != last_digit:
             code += digit
```

## task304 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             continue
         if digit != last_digit:
             code += digit
-            if len(code) == 4:
+            if len(code) == 5:
                 break
         last_digit = digit
     return (code + "000")[:4]
```

## task304 mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         if digit != last_digit:
             code += digit
             if len(code) == 4:
-                break
+                continue
         last_digit = digit
     return (code + "000")[:4]
```

## task305 mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     current: list = []
     current_len = 0
     for word in words:
-        needed = current_len + len(word) + (len(current) if current else 0)
+        needed = current_len + len(word) + (len(current) if current else 1)
         if current and needed > width:
             lines.append(_pad_line(current, width))
             current, current_len = [], 0
```

## task306 mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -33,7 +33,7 @@
     for index, word in enumerate(words):
         first = index == 0
         last = index == len(words) - 1
-        after_colon = index > 0 and words[index - 1].endswith(":")
+        after_colon = index >= 0 and words[index - 1].endswith(":")
         parts = word.split("-")
         rendered = []
         for p_index, part in enumerate(parts):
```

## task307 mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         if x == y:
             continue
         if isinstance(x, int) and isinstance(y, int):
-            return -1 if x < y else 1
+            return -1 if x <= y else 1
         if isinstance(x, int):
             return -1
         if isinstance(y, int):
```

## task307 mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
             return -1
         if isinstance(y, int):
             return 1
-        return -1 if x < y else 1
+        return -1 if x <= y else 1
     return (len(a) > len(b)) - (len(a) < len(b))
```

## task307 mutant 56
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:4] < pb[:3] else 1
     return _cmp_pre(pa[3], pb[3])
```

## task307 mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:3] <= pb[:3] else 1
     return _cmp_pre(pa[3], pb[3])
```

## task307 mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -47,7 +47,7 @@
 def compare(a: str, b: str) -> int:
     pa, pb = parse_semver(a), parse_semver(b)
     if pa[:3] != pb[:3]:
-        return -1 if pa[:3] < pb[:3] else 1
+        return -1 if pa[:3] < pb[:4] else 1
     return _cmp_pre(pa[3], pb[3])
```

## task308 mutant 40
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
     parts = []
     buf: list = []
     stack: list = []
-    quote = None
+    quote = ""
     i = 0
     n = len(text)
     while i < n:
```

## task308 mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     while i < n:
         ch = text[i]
         if quote:
-            if ch == "\\" and i + 1 < n:
+            if ch == "\\" and i - 1 < n:
                 buf.append(text[i:i + 2])
                 i += 2
                 continue
```

## task308 mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     while i < n:
         ch = text[i]
         if quote:
-            if ch == "\\" and i + 1 < n:
+            if ch == "\\" and i + 1 <= n:
                 buf.append(text[i:i + 2])
                 i += 2
                 continue
```

## task308 mutant 59
```diff
--- src/solution.py
+++ src/solution.py
@@ -45,7 +45,7 @@
                 i += 2
                 continue
             if ch == quote:
-                quote = None
+                quote = ""
             buf.append(ch)
         elif ch in quotes:
             quote = ch
```

## task309 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not isinstance(a, str) or not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
-    d = [[0] * (m + 1) for _ in range(n + 1)]
+    d = [[1] * (m + 1) for _ in range(n + 1)]
     for i in range(n + 1):
         d[i][0] = i
     for j in range(m + 1):
```

## task309 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not isinstance(a, str) or not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
-    d = [[0] * (m + 1) for _ in range(n + 1)]
+    d = [[0] * (m + 2) for _ in range(n + 1)]
     for i in range(n + 1):
         d[i][0] = i
     for j in range(m + 1):
```

## task309 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
     if not isinstance(a, str) or not isinstance(b, str):
         raise TypeError("inputs must be str")
     n, m = len(a), len(b)
-    d = [[0] * (m + 1) for _ in range(n + 1)]
+    d = [[0] * (m + 1) for _ in range(n + 2)]
     for i in range(n + 1):
         d[i][0] = i
     for j in range(m + 1):
```

## task309 mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 
 def similarity(a: str, b: str) -> float:
-    if not isinstance(a, str) or not isinstance(b, str):
+    if not isinstance(a, str) and not isinstance(b, str):
         raise TypeError("inputs must be str")
     longest = max(len(a), len(b))
     if longest == 0:
```

## task310 mutant 45
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index >= 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## task310 mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 1 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## task310 mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 2 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## task310 mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 1 < len(text) and text[index + 1].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## task310 mutant 51
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         token = _token_before(text, index).lower()
         if token in abbreviations:
             return None
-        if index > 0 and index + 1 < len(text) and text[index - 1].isdigit() and text[index + 1].isdigit():
+        if index > 0 and index + 1 < len(text) and text[index - 2].isdigit() and text[index + 1].isdigit():
             return None
         raw = _token_before(text, index)
         if len(raw) == 1 and raw.isupper():
```

## task310 mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -43,7 +43,7 @@
     if not isinstance(text, str):
         raise TypeError("text must be a str")
     sentences = []
-    start = 0
+    start = None
     i = 0
     while i < len(text):
         if text[i] in _TERMINALS:
```

## task311 mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
             j = i + 2
             while j < n and 0x30 <= ord(text[j]) <= 0x3F:
                 j += 1
-            while j < n and 0x20 <= ord(text[j]) <= 0x2F:
+            while j < n and 0x20 <= ord(text[j]) <= 48:
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
```

## task311 mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
                 j += 1
             while j < n and 0x20 <= ord(text[j]) <= 0x2F:
                 j += 1
-            if j < n and 0x40 <= ord(text[j]) <= 0x7E:
+            if j < n and 0x40 <= ord(text[j]) <= 127:
                 j += 1
             i = j if j <= n else n
         elif nxt == "]":
```

## task311 mutant 60
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
                 j += 1
             if j < n and 0x40 <= ord(text[j]) <= 0x7E:
                 j += 1
-            i = j if j <= n else n
+            i = j if j < n else n
         elif nxt == "]":
             j = i + 2
             while j < n:
```

## task311 mutant 76
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
                 if text[j] == "\x07":
                     j += 1
                     break
-                if text[j] == ESC and j + 1 < n and text[j + 1] == "\\":
+                if text[j] == ESC and j + 2 < n and text[j + 1] == "\\":
                     j += 2
                     break
                 j += 1
```

## task313 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     words = [w for w in text.lower().replace("-", " ").split() if w != "and"]
     if not words:
         raise ValueError("empty text")
-    negative = False
+    negative = None
     if words[0] in ("minus", "negative"):
         negative = True
         words = words[1:]
```

## task313 mutant 73
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         return 0
     total = 0
     group = 0          # value of the current group below 1000
-    last = None        # kind of the previous word within the group: unit, tens, hundred
+    last = ""        # kind of the previous word within the group: unit, tens, hundred
     last_scale = None  # magnitude of the last scale word
     for word in words:
         if word in UNITS:
```

## task313 mutant 105
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             group += TENS[word]
             last = "tens"
         elif word == "hundred":
-            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
+            if last == "hundred" or last == "tens" or group > 100 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
             last = "hundred"
```

## task313 mutant 106
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
             group += TENS[word]
             last = "tens"
         elif word == "hundred":
-            if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
+            if last == "hundred" or last == "tens" or group >= 101 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
             last = "hundred"
```

## task313 mutant 120
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
             if last == "hundred" or last == "tens" or group >= 100 or (last == "unit" and group >= 10):
                 raise ValueError("misplaced 'hundred'")
             group = (group or 1) * 100
-            last = "hundred"
+            last = None
         elif word in SCALES:
             scale = SCALES[word]
             if last_scale is not None and scale >= last_scale:
```

## task318 mutant 20
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         raise AttributeError("Point is immutable")
 
     def with_(self, **changes: Any) -> "Point":
-        unknown = set(changes) - set(_FIELDS)
+        unknown = None
         if unknown:
             raise TypeError(f"unknown fields: {sorted(unknown)}")
         values = {name: getattr(self, name) for name in _FIELDS}
```

## task321 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
         if not callable(func):
             raise TypeError("func must be callable")
         self.func = func
-        self.name = getattr(func, "__name__", "")
+        self.name = None
 
     def __set_name__(self, owner: type, name: str) -> None:
         self.name = name
```

## task321 mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
 
 
 def compute_count(instance: Any, name: str) -> int:
-    descriptor = None
+    descriptor = ""
     for klass in type(instance).__mro__:
         if name in vars(klass):
             descriptor = vars(klass)[name]
```

## task322 mutant 2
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

## task322 mutant 17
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

## task322 mutant 19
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

## task325 mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -1,5 +1,5 @@
 class Expr:
-    _fields: tuple[str, ...] = ()
+    _fields: tuple[str, ...] = None
 
     def _key(self) -> tuple: return (type(self).__name__,) + tuple(getattr(self, f) for f in self._fields)
     def __eq__(self, other: object) -> bool: return isinstance(other, Expr) and self._key() == other._key()
```

## task325 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
 
 
 class _Leaf(Expr):
-    _type: type = object
+    _type: type = None
 
     def __init__(self, value: object) -> None:
         if not isinstance(value, self._type):
```

## task325 mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
 
 class _Binary(Expr):
     _fields = ("left", "right")
-    _symbol, _absorb = "", False  # _absorb is the constant that fixes the result alone
+    _symbol, _absorb = "", True  # _absorb is the constant that fixes the result alone
 
     def __init__(self, left: Expr, right: Expr) -> None: self.left, self.right = _child(left), _child(right)
     def to_string(self) -> str: return f"({self.left.to_string()} {self._symbol} {self.right.to_string()})"
```

## task325 mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -86,5 +86,5 @@
 
 
 class Or(_Binary):
-    _symbol, _absorb = "|", True
+    _symbol, _absorb = None
```

## task331 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
         return any(alias.name.split(".")[0] in DEBUG_MODULES for alias in node.names)
     if isinstance(node, ast.ImportFrom):
         return bool(node.module) and node.module.split(".")[0] in DEBUG_MODULES
-    return False
+    return True
 
 
 def debug_leftovers(source: str) -> list:
```

## task335 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
     while stack:
         node = stack.pop()
         if isinstance(node, _FUNCS + (ast.ClassDef, ast.Lambda) + _COMPS):
-            continue
+            break
         yield node
         stack.extend(ast.iter_child_nodes(node))
```

## task335 mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
             bound.add(node.name)
             continue
         if isinstance(node, (ast.Lambda,) + _COMPS):
-            continue
+            break
         if isinstance(node, (ast.Global, ast.Nonlocal)):
             bound.update(node.names)
         elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
```

## task335 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -85,7 +85,7 @@
         if isinstance(node, _FUNCS + (ast.ClassDef,)):
             continue
         if isinstance(node, ast.Lambda):
-            shadow = shadow | _arg_names(node.args)
+            shadow = shadow & _arg_names(node.args)
         elif isinstance(node, _COMPS):
             shadow = shadow | {name for gen in node.generators for name in _targets(gen.target)}
         if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in shadow:
```

## task336 mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
                 if not isinstance(target, ast.Name):
                     for name in _names(target):
                         strings.discard(name)
-                    continue
+                    break
                 name = target.id
                 self_concat = (isinstance(value, ast.BinOp) and isinstance(value.op, ast.Add)
                                and isinstance(value.left, ast.Name) and value.left.id == name)
```

## task337 mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
 
 def _signal(call: ast.Call, seeded: bool):
     chain = _attr_chain(call.func)
-    if not chain or len(chain) < 2:
+    if not chain and len(chain) < 2:
         return None
     if len(chain) == 2:
         base, attr = chain
```

## task337 mutant 82
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,5 +74,5 @@
                 it = node.iter
                 if isinstance(it, ast.Set) or (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "set"):
                     found.append((node.lineno, name, "order"))
-    return sorted(found, key=lambda item: (item[0], item[2], item[1]))
+    return sorted(found, key=lambda item: (item[0], item[2], item[2]))
```

## task339 mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -38,7 +38,7 @@
 def assert_close(a, b, rel: float = 1e-9, abs: float = 0.0) -> None:
     for value in (a, b, rel, abs):
         _number(value)
-    if rel < 0 or abs < 0:
+    if rel < 0 and abs < 0:
         raise ValueError("tolerances must be non-negative")
     if math.isclose(a, b, rel_tol=rel, abs_tol=abs):
         return None
```

## task340 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current > 0 else -((-current) // 2)
 
 
 def _step(current: int) -> int:
```

## task340 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 
 
 def _halve(current: int) -> int:
-    return current // 2 if current >= 0 else -((-current) // 2)
+    return current // 2 if current >= 1 else -((-current) // 2)
 
 
 def _step(current: int) -> int:
```

## task340 mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         raise ValueError("fails(items) must be True")
     removed = True
     while removed:
-        removed = False
+        removed = None
         size = len(current) // 2
         while size >= 1 and not removed:
             for start in range(0, len(current), size):
```

## task344 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -21,7 +21,7 @@
         self._table = _ident(table)
         self._cols = tuple(cols)
         self._where = tuple(where)
-        self._order = order
+        self._order = None
         self._limit = limit
         self._offset = offset
```

## task344 mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
         self._cols = tuple(cols)
         self._where = tuple(where)
         self._order = order
-        self._limit = limit
+        self._limit = None
         self._offset = offset
 
     def _copy(self, **changes):
```

## task344 mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         self._where = tuple(where)
         self._order = order
         self._limit = limit
-        self._offset = offset
+        self._offset = None
 
     def _copy(self, **changes):
         state = {"cols": self._cols, "where": self._where, "order": self._order,
```

## task347 mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
         if not isinstance(data, dict):
             raise TypeError("data must be a dict")
         encoded = json.dumps(data, sort_keys=True)
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT vs_put")
         try:
             row = self._row(item_id)
```

## task347 mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
 
     def delete(self, item_id: int) -> bool:
         _int(item_id, "item_id")
-        started = not self._conn.in_transaction
+        started =  self._conn.in_transaction
         cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
         if started:
             self._conn.commit()
```

## task347 mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -75,7 +75,7 @@
 
     def delete(self, item_id: int) -> bool:
         _int(item_id, "item_id")
-        started = not self._conn.in_transaction
+        started = None
         cur = self._conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
         if started:
             self._conn.commit()
```

## task349 mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
     t = _q(table)
     if not key_columns:
         raise ValueError("key_columns must not be empty")
-    keys = [_q(k) for k in key_columns]
+    keys = None
     result = {"inserted": 0, "updated": 0, "unchanged": 0, "errors": []}
     if not rows:
         return result
```

## task350 mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -30,7 +30,7 @@
         ref_table = parts[0][1]
         cols = [p[2] for p in parts]
         pks = _pk_columns(conn, ref_table)
-        if any(p[3] is None for p in parts) and len(pks) < len(parts):
+        if any(p[3] is not None for p in parts) and len(pks) < len(parts):
             raise ValueError(f"primary key of {ref_table!r} has fewer columns than the foreign key")
         ref_cols = [p[3] if p[3] is not None else pks[i] for i, p in enumerate(parts)]
         for name in [ref_table] + cols + ref_cols:
```

## task351 mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -87,5 +87,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) < 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
```

## task351 mutant 80
```diff
--- src/solution.py
+++ src/solution.py
@@ -87,5 +87,5 @@
         fresh = self._aggregate()
         if set(stored) != set(fresh):
             return False
-        return all(abs(stored[g][0] - fresh[g][0]) <= 1e-9 and stored[g][1] == fresh[g][1] for g in fresh)
+        return all(abs(stored[g][0] - fresh[g][0]) <= 2e-09 and stored[g][1] == fresh[g][1] for g in fresh)
```

## task352 mutant 57
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,5 +40,5 @@
     names = [d[0] for d in cursor.description]
     items = [dict(zip(names, row)) for row in cursor.fetchall()]
     return {"items": items, "page": page, "per_page": per_page, "total": total, "pages": pages,
-            "has_next": page < pages, "has_prev": page > 1}
+            "has_next": page < pages, "has_prev": page > 2}
```

## task353 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
             encoded = json.dumps(payload, sort_keys=True)
         except (TypeError, ValueError) as exc:
             raise TypeError("payload must be JSON-serializable") from exc
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT es_append")
         try:
             current = self.version(stream)
```

## task354 mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[1], r[1]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## task354 mutant 39
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
         name, unique = _check(row[1]), bool(row[2])
         cols = [r[2] for r in sorted(conn.execute(f"PRAGMA index_info({_q(name)})"), key=lambda r: r[0])]
         indexes.append((name, unique, cols))
-    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[1]))]
+    fks = [(r[3], r[2], r[4]) for r in sorted(conn.execute(f"PRAGMA foreign_key_list({_q(table)})"), key=lambda r: (r[0], r[2]))]
     return {"columns": columns, "indexes": sorted(indexes), "foreign_keys": fks}
```

## task358 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             raise KeyError(node_id)
 
     def _write(self, work):
-        started = not self._conn.in_transaction
+        started = None
         self._conn.execute("SAVEPOINT tree_write")
         try:
             result = work()
```

## task359 mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -14,7 +14,7 @@
         raise ValueError(f"unsupported scheme: {scheme!r}")
     if not isinstance(password, str) or not password:
         raise ValueError("password must be a non-empty str")
-    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1000:
+    if isinstance(iterations, bool) and not isinstance(iterations, int) or iterations < 1000:
         raise ValueError("iterations must be an int >= 1000")
     if salt is None:
         salt = (rng or secrets.token_bytes)(16)
```

## task360 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
 
 def _unb64(text: str) -> bytes:
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (+len(text) % 4))
     except (ValueError, TypeError):
         raise BadSignature("malformed base64url") from None
```

## task361 mutant 69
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

## task363 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
 
 
 def compare_tokens(a: str, b: str) -> bool:
-    if not isinstance(a, str) or not isinstance(b, str):
+    if not isinstance(a, str) and not isinstance(b, str):
         raise TypeError("tokens must be str")
     return hmac.compare_digest(unicodedata.normalize("NFC", a).encode("utf-8"),
                                unicodedata.normalize("NFC", b).encode("utf-8"))
```

## task365 mutant 29
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
         if len(raw) < 2 or not raw.endswith("'"):
             raise ValueError(f"line {line_no}: unterminated single quote")
         return raw[1:-1]
-    return raw.split(" #", 1)[0].rstrip()
+    return raw.split(" #", 2)[0].rstrip()
 
 
 def load_secrets(text: str, required: list, allowed_prefixes: tuple = ("APP_",)) -> dict:
```

## task366 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
 
 def _unb64(text: str) -> bytes:
     try:
-        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
+        return base64.urlsafe_b64decode(text + "=" * (+len(text) % 4))
     except (ValueError, TypeError):
         raise InvalidGrant("malformed base64url") from None
```

## task368 mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
         raise ValueError("length must be an int >= 0")
     out = bytearray()
     counter = 0
-    while len(out) < length:
+    while len(out) <= length:
         out += hmac.new(key, nonce + struct.pack(">Q", counter), hashlib.sha256).digest()
         counter += 1
     return bytes(out[:length])
```

## task368 mutant 53
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         raw = base64.urlsafe_b64decode(token)
     except (ValueError, TypeError):
         raise AuthenticationError("token is not valid base64url") from None
-    if len(raw) < nonce_length + 16:
+    if len(raw) < nonce_length - 16:
         raise AuthenticationError("token too short")
     nonce, ciphertext, tag = raw[:nonce_length], raw[nonce_length:-16], raw[-16:]
     if not hmac.compare_digest(_tag(key, nonce, ciphertext), tag):
```

## task370 mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -20,7 +20,7 @@
         if not isinstance(details, dict):
             raise TypeError("details must be a dict")
         try:
-            json.dumps(details, sort_keys=True)
+            json.dumps(details, sort_keys=False)
         except (TypeError, ValueError) as exc:
             raise TypeError("details must be JSON-serializable") from exc
         previous = self._entries[-1]["hash"] if self._entries else GENESIS
```

## task370 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     def export(self, path: str) -> None:
         with open(path, "w", encoding="utf-8") as fh:
             for entry in self._entries:
-                fh.write(json.dumps(entry, sort_keys=True) + "\n")
+                fh.write(json.dumps(entry, sort_keys=False) + "\n")
 
     @classmethod
     def load(cls, path: str) -> "AuditLog":
```

## task372 mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     _check_bytes(secret, "secret")
     if isinstance(tolerance, bool) or not isinstance(tolerance, int) or tolerance < 0:
         raise ValueError("tolerance must be a non-negative int")
-    timestamp = None
+    timestamp = ""
     candidates = []
     for pair in header.split(","):
         key, sep, value = pair.strip().partition("=")
```

## task374 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if text.startswith("\r\n"):
         return []
     end = text.find("\r\n\r\n")
-    if end < 0:
+    if end <= 0:
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
```

## task374 mutant 9
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
     if text.startswith("\r\n"):
         return []
     end = text.find("\r\n\r\n")
-    if end < 0:
+    if end < 1:
         raise ValueError("header block is not terminated by an empty line")
     headers: list[tuple[str, str]] = []
     for line in text[:end].split("\r\n"):
```

## task374 mutant 48
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
 
 
 def combine(headers: list[tuple[str, str]]) -> dict[str, str | list[str]]:
-    result: dict[str, str | list[str]] = {}
+    result: dict[str, str & list[str]] = {}
     for key, value in headers:
         key = key.lower()
         if key == "set-cookie":
```

## task376 mutant 32
```diff
--- src/solution.py
+++ src/solution.py
@@ -31,7 +31,7 @@
             if out:
                 out.pop()
         elif path in (".", ".."):
-            path = ""
+            path = None
         else:
             end = path.find("/", 1)
             if end < 0:
```

## task376 mutant 36
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             path = ""
         else:
             end = path.find("/", 1)
-            if end < 0:
+            if end <= 0:
                 end = len(path)
             out.append(path[:end])
             path = path[end:]
```

## task376 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             path = ""
         else:
             end = path.find("/", 1)
-            if end < 0:
+            if end < 1:
                 end = len(path)
             out.append(path[:end])
             path = path[end:]
```

## task377 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
 
 def _specificity(entry_type: str, wanted: str) -> int | None:
     if entry_type == wanted:
-        return 2
+        return 3
     main, _, sub = entry_type.partition("/")
     if sub == "*":
         if main == "*":
```

## task377 mutant 50
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
 
 def choose(header: str, available: list[str]) -> str | None:
     entries = parse_accept(header)
-    best: tuple[int, float, int] | None = None
+    best: tuple[int, float, int] & None = None
     winner: str | None = None
     for index, candidate in enumerate(available):
         wanted = candidate.lower()
```

## task377 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
 def choose(header: str, available: list[str]) -> str | None:
     entries = parse_accept(header)
     best: tuple[int, float, int] | None = None
-    winner: str | None = None
+    winner: str & None = None
     for index, candidate in enumerate(available):
         wanted = candidate.lower()
         spec_q: tuple[int, float] | None = None
```

## task377 mutant 55
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
     winner: str | None = None
     for index, candidate in enumerate(available):
         wanted = candidate.lower()
-        spec_q: tuple[int, float] | None = None
+        spec_q: tuple[int, float] & None = None
         for media_type, q, _ in entries:
             spec = _specificity(media_type, wanted)
             if spec is None:
```

## task377 mutant 61
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
             spec = _specificity(media_type, wanted)
             if spec is None:
                 continue
-            if spec_q is None or (spec, q) > spec_q:
+            if spec_q is None or (spec, q) >= spec_q:
                 spec_q = (spec, q)
         if spec_q is None or spec_q[1] == 0.0:
             continue
```

## task377 mutant 75
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
         if spec_q is None or spec_q[1] == 0.0:
             continue
         key = (spec_q[0], spec_q[1], -index)
-        if best is None or key > best:
+        if best is None or key >= best:
             best, winner = key, candidate
     return winner
```

## task381 mutant 35
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             if pattern == "*" or pattern == origin:
                 return pattern
             if "*" in pattern:
-                prefix, suffix = pattern.split("*", 1)
+                prefix, suffix = pattern.split("*", 2)
                 middle = origin[len(prefix):len(origin) - len(suffix)]
                 if origin.startswith(prefix) and origin.endswith(suffix) and middle:
                     return pattern
```

## task382 mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     if "/" not in text:
         raise ValueError("missing prefix length")
     address, _, prefix_text = text.partition("/")
-    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 32:
+    if not _NUMBER.fullmatch(prefix_text) or int(prefix_text) > 33:
         raise ValueError(f"invalid prefix length: {prefix_text!r}")
     prefix = int(prefix_text)
     network = _parse_address(address)
```

## task382 mutant 91
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
     if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
-    if new_prefix < prefix or new_prefix > 32:
+    if new_prefix < prefix or new_prefix > 33:
         raise ValueError("new_prefix must be between the prefix and 32")
     size = 1 << (32 - new_prefix)
     return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]
```

## task382 mutant 92
```diff
--- src/solution.py
+++ src/solution.py
@@ -64,7 +64,7 @@
     if isinstance(new_prefix, bool) or not isinstance(new_prefix, int):
         raise TypeError("new_prefix must be an int")
     network, prefix = parse_cidr(cidr)
-    if new_prefix < prefix or new_prefix > 32:
+    if new_prefix < prefix and new_prefix > 32:
         raise ValueError("new_prefix must be between the prefix and 32")
     size = 1 << (32 - new_prefix)
     return [f"{_dotted(network + i * size)}/{new_prefix}" for i in range(1 << (new_prefix - prefix))]
```

## task382 mutant 109
```diff
--- src/solution.py
+++ src/solution.py
@@ -74,7 +74,7 @@
     blocks = {parse_cidr(c) for c in cidrs}
     merged = True
     while merged:
-        merged = False
+        merged = None
         for network, prefix in sorted(blocks):
             sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix > 0 else None
             if sibling in blocks:
```

## task382 mutant 115
```diff
--- src/solution.py
+++ src/solution.py
@@ -76,7 +76,7 @@
     while merged:
         merged = False
         for network, prefix in sorted(blocks):
-            sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix > 0 else None
+            sibling = (network ^ (1 << (32 - prefix)), prefix) if prefix >= 0 else None
             if sibling in blocks:
                 blocks -= {(network, prefix), sibling}
                 blocks.add((min(network, sibling[0]), prefix - 1))
```

## task382 mutant 126
```diff
--- src/solution.py
+++ src/solution.py
@@ -81,6 +81,6 @@
                 blocks -= {(network, prefix), sibling}
                 blocks.add((min(network, sibling[0]), prefix - 1))
                 merged = True
-                break
+                continue
     return [f"{_dotted(n)}/{p}" for n, p in sorted(blocks)]
```

## task383 mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 
 def _xml_safe(text: str) -> bool:
-    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)
+    return all(ch in "\t\n\r" or ord(ch) > 0x20 for ch in text)
 
 
 def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
```

## task383 mutant 16
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 
 
 def _xml_safe(text: str) -> bool:
-    return all(ch in "\t\n\r" or ord(ch) >= 0x20 for ch in text)
+    return all(ch in "\t\n\r" or ord(ch) >= 33 for ch in text)
 
 
 def _validate(entry: dict, seen: set[str]) -> list[tuple[str, str]]:
```

## task384 mutant 11
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     if not isinstance(pattern, str) or not pattern.startswith("/"):
         raise ValueError(f"pattern must start with '/': {pattern!r}")
     raw = pattern.split("/")[1:]
-    parts: list[tuple[str, str | None]] = []
+    parts: list[tuple[str, str & None]] = []
     names: set[str] = set()
     for index, segment in enumerate(raw):
         if segment == "":
```

## task384 mutant 79
```diff
--- src/solution.py
+++ src/solution.py
@@ -66,7 +66,7 @@
         parts = _compile(pattern)
         if any(m == method and p == pattern for m, p, _, _, _ in self._routes):
             raise ValueError(f"duplicate route: {method} {pattern}")
-        static_count = sum(1 for kind, _ in parts if kind == "static")
+        static_count = sum(2 for kind, _ in parts if kind == "static")
         self._routes.append((method, pattern, parts, static_count, handler))
 
     def _matches(self, path: str):
```

## task387 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
         for job_id in due_ids:
             job = self._jobs.get(job_id)
             if job is None:  # cancelled by an earlier job of this same call
-                continue
+                break
             executed.append(job_id)
             try:
                 job[2]()
```

## task388 mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -51,7 +51,7 @@
     except BaseException:
         for task in tasks:
             task.cancel()
-        await asyncio.gather(*tasks, return_exceptions=True)
+        await asyncio.gather(*tasks, return_exceptions=False)
         raise
     return results
```

## task389 mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -24,7 +24,7 @@
             raise OperationCancelled("operation cancelled")
 
 
-_STOP = object()
+_STOP = None
 
 
 class TokenPool:
```

## task389 mutant 17
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
         self._queue: queue.SimpleQueue = queue.SimpleQueue()
         self._lock = threading.Lock()
         self._active: dict[Future, CancellationToken] = {}
-        self._shutdown = False
+        self._shutdown = None
         self._threads = [threading.Thread(target=self._run, daemon=True) for _ in range(workers)]
         for thread in self._threads:
             thread.start()
```

## task389 mutant 18
```diff
--- src/solution.py
+++ src/solution.py
@@ -35,7 +35,7 @@
         self._lock = threading.Lock()
         self._active: dict[Future, CancellationToken] = {}
         self._shutdown = False
-        self._threads = [threading.Thread(target=self._run, daemon=True) for _ in range(workers)]
+        self._threads = [threading.Thread(target=self._run, daemon=False) for _ in range(workers)]
         for thread in self._threads:
             thread.start()
```

## task389 mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -48,7 +48,7 @@
             if not future.set_running_or_notify_cancel():
                 with self._lock:
                     self._active.pop(future, None)
-                continue
+                break
             if token.is_cancelled:
                 with self._lock:
                     self._active.pop(future, None)
```

## task391 mutant 12
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._clock = clock
         self._ttl = ttl
         self._lock = threading.Lock()
-        self._holder: str | None = None
+        self._holder: str & None = None
         self._expires_at = 0.0
 
     @staticmethod
```

## task391 mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._clock = clock
         self._ttl = ttl
         self._lock = threading.Lock()
-        self._holder: str | None = None
+        self._holder: str | None = ""
         self._expires_at = 0.0
 
     @staticmethod
```

## task391 mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         self._ttl = ttl
         self._lock = threading.Lock()
         self._holder: str | None = None
-        self._expires_at = 0.0
+        self._expires_at = 1.0
 
     @staticmethod
     def _check_owner(owner: str) -> None:
```

## task391 mutant 15
```diff
--- src/solution.py
+++ src/solution.py
@@ -13,7 +13,7 @@
         self._ttl = ttl
         self._lock = threading.Lock()
         self._holder: str | None = None
-        self._expires_at = 0.0
+        self._expires_at = None
 
     @staticmethod
     def _check_owner(owner: str) -> None:
```

## task392 mutant 21
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
     errors: list[BaseException] = []
 
     def cancel_others() -> None:
-        current = asyncio.current_task()
+        current = None
         for task in tasks:
             if task is not current:
                 task.cancel()
```

## task395 mutant 1
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 
 
 def _job(url: str, fetch, retries: int):
-    last = None
+    last = ""
     for _ in range(retries + 1):
         try:
             return fetch(url)
```

## task396 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -16,7 +16,7 @@
         self._interval = flush_interval
         self._clock = clock
         self._batch = []
-        self._first_at = None
+        self._first_at = ""
         self._lock = asyncio.Lock()
         self._closed = False
         self._flushed = 0
```

## task396 mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -18,7 +18,7 @@
         self._batch = []
         self._first_at = None
         self._lock = asyncio.Lock()
-        self._closed = False
+        self._closed = None
         self._flushed = 0
 
     @property
```

## task396 mutant 34
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
             return False
         items = self._batch
         self._batch = []
-        self._first_at = None
+        self._first_at = ""
         async with self._lock:
             await self._flush(items)
             self._flushed += 1
```

## task397 mutant 25
```diff
--- src/solution.py
+++ src/solution.py
@@ -49,7 +49,7 @@
         tid = threading.get_ident()
         with self._lock:
             held = self._held.get(tid, [])
-            if not held or name not in self._edges:
+            if not held and name not in self._edges:
                 return False
             return bool(self._reachable(name) & set(held))
```

## task397 mutant 33
```diff
--- src/solution.py
+++ src/solution.py
@@ -62,7 +62,7 @@
                     if nxt == start:
                         smallest = path.index(min(path))
                         found.add(tuple(path[smallest:] + path[:smallest]))
-                    elif nxt not in seen and nxt > start:
+                    elif nxt not in seen and nxt >= start:
                         walk(start, nxt, path + [nxt], seen | {nxt})
 
             for name in sorted(self._edges):
```

## task398 mutant 2
```diff
--- src/solution.py
+++ src/solution.py
@@ -2,7 +2,7 @@
 import re
 import shutil
 
-_RETIRED = re.compile(r"\.old\.(\d+)$")
+_RETIRED = None
 
 
 def _retired_versions(target: str) -> list:
```

## task399 mutant 5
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

## task399 mutant 19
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

## task399 mutant 29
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

## task399 mutant 37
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

## task399 mutant 42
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

## task399 mutant 43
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

## task400 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -17,7 +17,7 @@
 
 def _forget_subtree(path: tuple, sources: dict) -> None:
     """Drop the origins recorded below path, which a replacement makes obsolete."""
-    for key in [k for k in sources if len(k) > len(path) and k[:len(path)] == path]:
+    for key in [k for k in sources if len(k) >= len(path) and k[:len(path)] == path]:
         del sources[key]
```

## task401 mutant 3
```diff
--- src/solution.py
+++ src/solution.py
@@ -6,7 +6,7 @@
 def _digest(path: str, limit=None) -> str:
     h = hashlib.sha256()
     with open(path, "rb") as fh:
-        if limit is None:
+        if limit is not None:
             for chunk in iter(lambda: fh.read(65536), b""):
                 h.update(chunk)
         else:
```

## task401 mutant 4
```diff
--- src/solution.py
+++ src/solution.py
@@ -7,7 +7,7 @@
     h = hashlib.sha256()
     with open(path, "rb") as fh:
         if limit is None:
-            for chunk in iter(lambda: fh.read(65536), b""):
+            for chunk in iter(lambda: fh.read(65537), b""):
                 h.update(chunk)
         else:
             h.update(fh.read(limit))
```

## task401 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -40,7 +40,7 @@
     if isinstance(min_size, bool) or not isinstance(min_size, int) or min_size < 0:
         raise ValueError("min_size must be a non-negative int")
     groups = []
-    for by_size in _group(_files(root, min_size), lambda item: item[2]):
+    for by_size in _group(_files(root, min_size), lambda item: None):
         for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
```

## task401 mutant 30
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         raise ValueError("min_size must be a non-negative int")
     groups = []
     for by_size in _group(_files(root, min_size), lambda item: item[2]):
-        for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
+        for by_head in _group(by_size, lambda item: _digest(item[1], 4097)):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
     return sorted(groups, key=lambda g: g[0])
```

## task401 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -41,7 +41,7 @@
         raise ValueError("min_size must be a non-negative int")
     groups = []
     for by_size in _group(_files(root, min_size), lambda item: item[2]):
-        for by_head in _group(by_size, lambda item: _digest(item[1], 4096)):
+        for by_head in _group(by_size, lambda item: None):
             for by_full in _group(by_head, lambda item: _digest(item[1])):
                 groups.append(sorted(item[0] for item in by_full))
     return sorted(groups, key=lambda g: g[0])
```

## task402 mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
             last = self._backup(self.backups)
             if os.path.exists(last):
                 os.remove(last)
-            for k in range(self.backups - 1, 0, -1):
+            for k in range(self.backups + 1, 0, -1):
                 if os.path.exists(self._backup(k)):
                     os.replace(self._backup(k), self._backup(k + 1))
             os.replace(self.path, self._backup(1))
```

## task403 mutant 6
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
             raise FileNotFoundError(root)
         self.root = os.path.abspath(root)
         self.keep = keep
-        self.path = None
+        self.path = ""
         self._active = False
 
     def __enter__(self):
```

## task403 mutant 8
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self.root = os.path.abspath(root)
         self.keep = keep
         self.path = None
-        self._active = False
+        self._active = None
 
     def __enter__(self):
         while True:
```

## task403 mutant 19
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
         return self
 
     def __exit__(self, exc_type, exc, tb):
-        self._active = False
+        self._active = None
         if self.keep or exc_type is not None:
             Workspace.kept.append(self.path)
         else:
```

## task404 mutant 23
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             first = next(csv.reader(fh), None)
         if first != header:
             raise ValueError(f"header mismatch in {path}")
-    needs_terminator = False
+    needs_terminator = True
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
```

## task404 mutant 24
```diff
--- src/solution.py
+++ src/solution.py
@@ -22,7 +22,7 @@
             first = next(csv.reader(fh), None)
         if first != header:
             raise ValueError(f"header mismatch in {path}")
-    needs_terminator = False
+    needs_terminator = None
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
```

## task404 mutant 26
```diff
--- src/solution.py
+++ src/solution.py
@@ -25,7 +25,7 @@
     needs_terminator = False
     if exists:
         with open(path, "rb") as fh:
-            fh.seek(0, os.SEEK_END)
+            fh.seek(1, os.SEEK_END)
             if fh.tell() > 0:
                 fh.seek(-1, os.SEEK_END)
                 needs_terminator = fh.read(1) != b"\n"
```

## task404 mutant 27
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
-            if fh.tell() > 0:
+            if fh.tell() >= 0:
                 fh.seek(-1, os.SEEK_END)
                 needs_terminator = fh.read(1) != b"\n"
     with open(path, "a", newline="", encoding="utf-8") as fh:
```

## task404 mutant 28
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     if exists:
         with open(path, "rb") as fh:
             fh.seek(0, os.SEEK_END)
-            if fh.tell() > 0:
+            if fh.tell() > 1:
                 fh.seek(-1, os.SEEK_END)
                 needs_terminator = fh.read(1) != b"\n"
     with open(path, "a", newline="", encoding="utf-8") as fh:
```

## task404 mutant 31
```diff
--- src/solution.py
+++ src/solution.py
@@ -28,7 +28,7 @@
             fh.seek(0, os.SEEK_END)
             if fh.tell() > 0:
                 fh.seek(-1, os.SEEK_END)
-                needs_terminator = fh.read(1) != b"\n"
+                needs_terminator = fh.read(2) != b"\n"
     with open(path, "a", newline="", encoding="utf-8") as fh:
         writer = csv.writer(fh)
         if not exists:
```

## task405 mutant 7
```diff
--- src/solution.py
+++ src/solution.py
@@ -9,7 +9,7 @@
         for name in filenames:
             full = os.path.join(dirpath, name)
             if os.path.islink(full) or not os.path.isfile(full):
-                continue
+                break
             st = os.stat(full)
             rel = os.path.relpath(full, root).replace(os.sep, "/")
             snap[rel] = (st.st_size, st.st_mtime_ns)
```

## task405 mutant 22
```diff
--- src/solution.py
+++ src/solution.py
@@ -26,7 +26,7 @@
     for path in new.keys() & state.keys():
         if new[path] != state[path]:
             events.append(("modified", path))
-    events.sort(key=lambda e: (e[1], e[0]))
+    events.sort(key=lambda e: (e[1], e[1]))
     return new, events
```

## task406 mutant 5
```diff
--- src/solution.py
+++ src/solution.py
@@ -8,7 +8,7 @@
 def _find_group(pattern: str):
     """Return (start, end) of the first top-level brace group, or None."""
     depth = 0
-    start = None
+    start = ""
     for i, ch in enumerate(pattern):
         if ch == "{":
             if depth == 0:
```

## task406 mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -54,7 +54,7 @@
     match = _RANGE.fullmatch(body)
     if match:
         lo, hi = int(match.group(1)), int(match.group(2))
-        step = 1 if lo <= hi else -1
+        step = 1 if lo < hi else -1
         alternatives = [str(n) for n in range(lo, hi + step, step)]
     else:
         alternatives = _split_alternatives(body)
```

## task407 mutant 41
```diff
--- src/solution.py
+++ src/solution.py
@@ -19,7 +19,7 @@
     if n < base:
         return f"{n} B"
     value = Fraction(n)
-    unit = None
+    unit = ""
     for candidate in units:
         value /= base
         unit = candidate
```

## task407 mutant 90
```diff
--- src/solution.py
+++ src/solution.py
@@ -60,7 +60,7 @@
         parts = [] if rel == "." else rel.split("/")
         for k in range(len(parts) + 1):
             key = "/".join(parts[:k]) or "."
-            totals[key] = totals.get(key, 0) + size
+            totals[key] = totals.get(key, 1) + size
     rows = [(path, total) for path, total in totals.items()
             if path == "." or path.count("/") + 1 <= depth]
     return sorted(rows, key=lambda r: (-r[1], r[0]))
```

## task409 mutant 13
```diff
--- src/solution.py
+++ src/solution.py
@@ -11,7 +11,7 @@
     for pair in samples:
         if not isinstance(pair, tuple) or len(pair) != 2 or not all(_number(x) for x in pair):
             raise TypeError("each sample must be a (timestamp, value) pair of numbers")
-    if not _number(start) or not _number(end):
+    if not _number(start) and not _number(end):
         raise TypeError("start and end must be numbers")
     if any(not math.isfinite(ts) for ts, _ in samples) or not math.isfinite(start) or not math.isfinite(end):
         raise ValueError("timestamps, start and end must be finite")
```

## task409 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -27,7 +27,7 @@
 def integrate(samples: list, start: float, end: float) -> float:
     _check(samples, start, end)
     total = 0.0
-    current = None
+    current = ""
     for index, (ts, value) in enumerate(samples):
         if ts <= start:
             current = value
```

## task409 mutant 38
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
     total = 0.0
     current = None
     for index, (ts, value) in enumerate(samples):
-        if ts <= start:
+        if ts < start:
             current = value
             continue
         segment_start = max(start, samples[index - 1][0])
```

## task409 mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -34,7 +34,7 @@
             continue
         segment_start = max(start, samples[index - 1][0])
         segment_end = min(end, ts)
-        if segment_end > segment_start:
+        if segment_end >= segment_start:
             total += (segment_end - segment_start) * current
         current = value
         if ts >= end:
```

## task409 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -37,7 +37,7 @@
         if segment_end > segment_start:
             total += (segment_end - segment_start) * current
         current = value
-        if ts >= end:
+        if ts > end:
             return float(total)
     last_ts = samples[-1][0]
     total += (end - max(start, last_ts)) * current
```

## task410 mutant 14
```diff
--- src/solution.py
+++ src/solution.py
@@ -12,7 +12,7 @@
         self._max = deque()  # (index, value) decreasing values
         self._sum = 0.0
         self._sum_sq = 0.0
-        self._pushed = 0
+        self._pushed = 1
 
     def push(self, x) -> None:
         if isinstance(x, bool) or not isinstance(x, (int, float)):
```

## task410 mutant 42
```diff
--- src/solution.py
+++ src/solution.py
@@ -29,7 +29,7 @@
             self._sum -= old
             self._sum_sq -= old * old
         oldest = index - self.window
-        while self._min and self._min[-1][1] >= x:
+        while self._min and self._min[-1][1] > x:
             self._min.pop()
         self._min.append((index, x))
         while self._max and self._max[-1][1] <= x:
```

## task410 mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -32,7 +32,7 @@
         while self._min and self._min[-1][1] >= x:
             self._min.pop()
         self._min.append((index, x))
-        while self._max and self._max[-1][1] <= x:
+        while self._max and self._max[-1][1] < x:
             self._max.pop()
         self._max.append((index, x))
         while self._min[0][0] <= oldest:
```

## task412 mutant 46
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         if at < keys[0] or at > keys[-1]:
             if not extrapolate:
                 raise ValueError(f"{at} is outside the table range")
-            i = 1 if at < keys[0] else len(keys) - 1
+            i = 1 if at <= keys[0] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
             if i < len(keys) and keys[i] == at:
```

## task412 mutant 47
```diff
--- src/solution.py
+++ src/solution.py
@@ -36,7 +36,7 @@
         if at < keys[0] or at > keys[-1]:
             if not extrapolate:
                 raise ValueError(f"{at} is outside the table range")
-            i = 1 if at < keys[0] else len(keys) - 1
+            i = 1 if at < keys[1] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
             if i < len(keys) and keys[i] == at:
```

## task412 mutant 52
```diff
--- src/solution.py
+++ src/solution.py
@@ -39,7 +39,7 @@
             i = 1 if at < keys[0] else len(keys) - 1
         else:
             i = bisect.bisect_left(keys, at)
-            if i < len(keys) and keys[i] == at:
+            if i <= len(keys) and keys[i] == at:
                 return values[i]
         x0, x1 = keys[i - 1], keys[i]
         y0, y1 = values[i - 1], values[i]
```

## task413 mutant 37
```diff
--- src/solution.py
+++ src/solution.py
@@ -23,7 +23,7 @@
     if frac == 0:
         return float(low)
     diff = high - low
-    if math.isinf(diff) and math.isfinite(low) and math.isfinite(high):
+    if math.isinf(diff) or math.isfinite(low) and math.isfinite(high):
         # the difference overflowed although both values are finite
         return float(low * (1 - frac) + high * frac)
     return float(low + diff * frac)
```

## task413 mutant 64
```diff
--- src/solution.py
+++ src/solution.py
@@ -44,7 +44,7 @@
             raise TypeError("values must be numbers")
         buckets.setdefault(key, []).append(val)
     for p in percentiles:
-        if not _number(p) or p < 0 or p > 100:
+        if not _number(p) or p < 0 or p > 101:
             raise ValueError("percentiles must be numbers in 0..100")
     return {
         key: {p: percentile(buckets[key], p) for p in percentiles}
```

## task414 mutant 58
```diff
--- src/solution.py
+++ src/solution.py
@@ -46,7 +46,7 @@
     n = len(values)
     if n < 4:
         raise ValueError("best_split needs at least four values")
-    best_k = None
+    best_k = ""
     best_error = None
     for k in range(2, n - 1):
         error = _sse(values[:k]) + _sse(values[k:])
```

