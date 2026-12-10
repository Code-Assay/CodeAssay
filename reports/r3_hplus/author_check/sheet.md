# Check of 60 added tests by an author

For each test: does the description state what the test asserts? Verdicts: `stated`, `not_stated`, or `unclear` (the description can be read in two ways and the test holds under one only). Write the verdict and a short reason in `sheet.csv`.

## 1. task249, `test_rule20_group_with_other_characters_raises_value_error`

Description of the task:

```text
"Implement expand_ipv6(text: str) -> str and normalize_ipv6(text: str) -> str without using the ipaddress module. An input is a textual IPv6 address made of hexadecimal groups separated by single colons, with at most one '::' standing for one or more zero groups, and optionally an embedded IPv4 address as the final part in dotted decimal form (four decimal numbers 0 to 255), which counts as two groups. expand_ipv6 returns all eight groups written as exactly four lowercase hexadecimal digits each, joined by colons. normalize_ipv6 returns the RFC 5952 form: lowercase hexadecimal, leading zeros removed from every group, the longest run of two or more consecutive zero groups replaced by '::' (the first such run when several have the same length), and a run of a single zero group never compressed; the embedded IPv4 form is not preserved. Both raise ValueError for: more than one '::', a group with more than four hexadecimal digits or with non-hexadecimal characters, an empty group other than those forming '::', a total group count other than eight after expansion, a zone suffix after '%', a prefix after '/', or square brackets. Input that is not a str raises TypeError. Example: normalize_ipv6('2001:0db8:0000:0000:0000:0000:0000:0001') == '2001:db8::1', normalize_ipv6('1:0:0:2:0:0:0:3') == '1:0:0:2::3', and expand_ipv6('::ffff:192.0.2.1') == '0000:0000:0000:0000:0000:ffff:c000:0201'."
```

Rule of the test. rule 20: or with non-hexadecimal characters

Test (helpers and imports of the file are in `suites/hplus/task249/test_hplus.py`):

```python
def test_rule20_group_with_other_characters_raises_value_error():
    """Rule 20: or with non-hexadecimal characters"""
    for bad in ("::+1", "::0x1", "1:2:3:4:5:6:7: 8", "::1_0"):
        with pytest.raises(ValueError):
            expand_ipv6(bad)
```

## 2. task335, `test_rule20_declarations_come_in_the_order_of_their_lines`

Description of the task:

```text
"Implement global_usage(source: str) -> dict with keys 'declarations', 'writes', and 'reads'. Parse source with ast. Module-level names are the names bound at the top level of the module by assignment (including augmented and annotated assignment with a value, tuple targets, and for-loop targets), by def or class statements, and by imports (the bound alias). Statements nested inside a module-level if, for, while, try, or with block do not bind module-level names. declarations lists (line, 'global' or 'nonlocal', name) for every global and nonlocal statement anywhere in the module, one entry per name, sorted by line then name. writes is the sorted list of module-level names that are assigned inside a function body (in nested blocks at any depth, but not in a nested function or class) that also holds a global declaration of that name; a declaration in one function never applies to another function. reads is the sorted list of module-level names that are loaded (ast.Load) inside a function body without being bound in that function: a name counts as bound in a function when it is a parameter, is assigned or used as a loop or with-as or except-as target, is defined as a nested function or class, is imported, or is declared global or nonlocal there. Names that are not module-level are never listed in reads; a builtin name is listed only when the module itself binds it at the top level (for example len = 5). Names inside nested functions are analyzed for the nested function's own bindings. Comprehension targets and lambda parameters bind only inside that comprehension or lambda: they do not count as bound in the function, and a name loaded inside a comprehension or lambda is a read of the function unless it is such a target or parameter. Invalid source raises SyntaxError; non-str source raises TypeError. Example: the module x = 1, def f(): global x; x = 2, def g(): return x gives {'declarations': [(3, 'global', 'x')], 'writes': ['x'], 'reads': ['x']}."
```

Rule of the test. rule 20: sorted by line

Test (helpers and imports of the file are in `suites/hplus/task335/test_hplus.py`):

```python
def test_rule20_declarations_come_in_the_order_of_their_lines():
    """Rule 20: sorted by line"""
    result = usage(
        "def first():",
        "    global zed",
        "def second():",
        "    global alpha",
    )
    assert result["declarations"] == [(2, "global", "zed"), (4, "global", "alpha")]
    result = usage(
        "def outer():",
        "    def inner():",
        "        global deep",
        "    return inner",
        "def other():",
        "    global flat",
    )
    assert result["declarations"] == [(3, "global", "deep"), (6, "global", "flat")]
```

## 3. task219, `test_rule32_read_inside_a_comprehension_counts`

Description of the task:

```text
"unused_locals(source: str) -> dict[str, list[str]] parses a string of Python source with the ast module and returns a dict that maps the qualified name of every function that has at least one unused local to the sorted list of those local names; functions without unused locals are absent and an empty dict is returned for a module without any. Every def and async def is inspected, at module level, inside classes, and inside other functions, and the qualified name joins the enclosing class and function names with dots, giving 'C.m' for a method, 'outer.inner' for a nested function, and 'C.m.helper' for a function inside a method; keys are in the order of the def lines. A local of a function is a plain name bound directly in the function's own scope: a target of =, of an augmented assignment, or of an annotated assignment that has a value (an annotation without a value binds nothing), including names inside tuple, list, and starred unpacking targets, the target of a for or async for statement, the as name of a with item or an except handler, and the target of the walrus operator. Names bound inside a nested def, lambda, class, or comprehension belong to that nested scope and are not locals of the function. A local is read when a Name node with Load context of that name appears anywhere inside the function, including nested functions, lambdas, classes, and comprehensions, regardless of whether the read comes before or after the binding; the target of an augmented assignment such as x += 1 also counts as a read. These names are never reported: names starting with an underscore, names declared global or nonlocal in that function, and the function's own parameters. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: unused_locals('class C:\\n    def m(self, xs):\\n        total = 0\\n        unused = 5\\n        for i in xs:\\n            total += 1\\n        return total\\n\\ndef f():\\n    a = 1\\n    b = 2\\n    return a\\n') -> {'C.m': ['i', 'unused'], 'f': ['b']} because i and unused are never read in m, and b is never read in f."
```

Rule of the test. rule 32: anywhere inside the function, including [...] comprehensions

Test (helpers and imports of the file are in `suites/hplus/task219/test_hplus.py`):

```python
def test_rule32_read_inside_a_comprehension_counts():
    """Rule 32: anywhere inside the function, including [...] comprehensions"""
    src = (
        "def f(rows):\n"
        "    scale = 2\n"
        "    offset = 1\n"
        "    spare = 0\n"
        "    return {r: r * scale for r in rows}, sum(r + offset for r in rows)\n"
    )
    assert unused_locals(src) == {"f": ["spare"]}
```

## 4. task121, `test_rule05_page_past_the_end_is_an_empty_list`

Description of the task:

```text
'paginate(db_path, table, page, page_size) returns the rows for a 1-based page of an existing table (page 1 is the first page, offset = (page-1)*page_size), ordered by rowid, using LIMIT/OFFSET. Each row is returned as a plain tuple of its column values in table (SELECT *) order, and the result is a list of such tuples (empty list when the page is past the end). The table name must be a valid identifier ([A-Za-z_][A-Za-z0-9_]*). Raises ValueError for an invalid table name or page/page_size < 1. Example: with 5 rows, paginate("db.sqlite", "t", 2, 2) returns [row3, row4].'
```

Rule of the test. rule 5: (empty list when the page is past the end)

Test (helpers and imports of the file are in `suites/hplus/task121/test_hplus.py`):

```python
def test_rule05_page_past_the_end_is_an_empty_list(tmp_path):
    """Rule 5: (empty list when the page is past the end)"""
    db = _make_events(tmp_path, 4)
    assert paginate(db, "events", 2, 4) == []
    assert paginate(db, "events", 3, 2) == []
    assert paginate(db, "events", 50, 1) == []
```

## 5. task325, `test_rule21_rules_apply_to_the_simplified_children`

Description of the task:

```text
"Implement an interpreter for boolean expressions built from node classes that share a base class Expr. Var(name: str) is a variable (a non-str name raises TypeError); Const(value: bool) is a constant (a non-bool value, including 0 and 1, raises TypeError); Not(expr), And(left, right), and Or(left, right) take child nodes, and a child that is not an Expr raises TypeError. Every node has evaluate(self, env: dict[str, bool]) -> bool, where a variable missing from env raises KeyError and an env value that is not a bool raises TypeError; variables(self) -> list[str] returns the distinct variable names in the expression sorted in ascending order; to_string(self) -> str renders Var as its name, Const as 'true' or 'false', Not as '!' followed directly by the child, And as '(' + left + ' & ' + right + ')', and Or as '(' + left + ' | ' + right + ')', with parentheses around every And and Or. simplify(self) -> Expr returns a new expression without changing the original: the children are simplified first, then And with a Const(False) side becomes Const(False) and with a Const(True) side becomes the other side; Or with a Const(True) side becomes Const(True) and with a Const(False) side becomes the other side; Not(Const(x)) becomes Const(not x); Not(Not(e)) becomes e; otherwise the node is rebuilt from the simplified children. Var and Const simplify to themselves. Nodes compare equal when they have the same class and structurally equal fields, and equal nodes have equal hashes. Example: And(Var('a'), Const(True)).simplify() == Var('a') and Or(Var('a'), Const(True)).to_string() == '(a | true)'."
```

Rule of the test. rule 21: the children are simplified first

Test (helpers and imports of the file are in `suites/hplus/task325/test_hplus.py`):

```python
def test_rule21_rules_apply_to_the_simplified_children():
    """Rule 21: the children are simplified first"""
    p, q = Var("p"), Var("q")
    assert And(Or(p, Const(True)), q).simplify() == q
    assert Or(q, Not(Const(True))).simplify() == q
    assert Not(Or(p, Const(True))).simplify() == Const(False)
    assert Or(And(p, Const(False)), And(Const(True), q)).simplify() == q
```

## 6. task317, `test_rule18_insert_at_another_pos_does_not_merge`

Description of the task:

```text
"Implement class TextBuffer, an editable text with undo and redo built from command objects. TextBuffer() starts empty; the property text -> str is the current content. insert(self, pos: int, text: str) -> None inserts text at index pos; delete(self, pos: int, length: int) -> None removes length characters starting at pos. pos and length must be int and not bool (TypeError); text must be str (TypeError); pos must satisfy 0 <= pos <= len(self.text), else IndexError; length must be >= 0, else ValueError; pos + length must be <= len(self.text), else IndexError. Inserting an empty string or deleting with length 0 changes nothing and records no command. Each other edit becomes a command with apply and revert and is pushed on the undo stack, and any new edit clears the redo stack. Merging rule: when the command on top of the undo stack is an insert command and the new insert has pos equal to that command's position plus the length of its text, the new text is appended to that command instead of pushing a new one, so one undo removes the whole run; the rule looks only at the top of the undo stack, so it also applies to an insert that is on top after an undo; a delete never merges and an insert never merges into a delete. undo(self) -> bool reverts the top command, moves it to the redo stack, and returns True, or returns False when the undo stack is empty; redo(self) -> bool re-applies the most recently undone command and returns True, or returns False when the redo stack is empty. Example: b = TextBuffer(); b.insert(0, 'ab'); b.insert(2, 'c'); b.text == 'abc'; b.undo() returns True and b.text == '' because the two inserts merged; b.redo() returns True and b.text == 'abc'."
```

Rule of the test. rule 18: the new insert has pos equal to that command's position plus the length of its text

Test (helpers and imports of the file are in `suites/hplus/task317/test_hplus.py`):

```python
def test_rule18_insert_at_another_pos_does_not_merge():
    """Rule 18: the new insert has pos equal to that command's position plus the length of its text"""
    b = TextBuffer()
    b.insert(0, "hello")
    b.insert(2, "XY")
    assert b.text == "heXYllo"
    assert b.undo() is True
    assert b.text == "hello"
    assert b.undo() is True
    assert b.text == ""
    c = TextBuffer()
    c.insert(0, "wxyz")
    c.insert(0, "ab")
    c.insert(4, "Q")
    assert c.text == "abwxQyz"
    assert c.undo() is True
    assert c.text == "abwxyz"
    assert c.undo() is True
    assert c.text == "wxyz"
```

## 7. task181, `test_rule01_dimension_that_is_not_a_number_raises_value_error`

Description of the task:

```text
>
  Implement the Visitor pattern with double dispatch over a small shape hierarchy.
  Shapes: Circle(radius), Rectangle(width, height), Square(side). Every dimension must be
  an int or float (bool is rejected) that is > 0, otherwise raise ValueError. Each shape
  exposes accept(visitor) which dispatches to the correct visitor method and returns its
  result: Circle.accept calls visitor.visit_circle(self), Rectangle.accept calls
  visitor.visit_rectangle(self), Square.accept calls visitor.visit_square(self). Provide two
  concrete visitors, AreaVisitor and PerimeterVisitor, each implementing visit_circle,
  visit_rectangle, and visit_square, all returning a float. Areas: circle = pi*r*r (use
  math.pi), rectangle = width*height, square = side*side. Perimeters: circle = 2*pi*r,
  rectangle = 2*(width+height), square = 4*side. Also provide a function
  total_area(shapes: list, visitor) -> float that returns the sum of shape.accept(visitor)
  over all shapes; it must raise TypeError if visitor lacks any of the three visit_ methods
  (checked via callable attributes before iterating). For example: Square(3).accept(AreaVisitor())
  == 9.0 and Rectangle(2, 5).accept(PerimeterVisitor()) == 14.0.
```

Rule of the test. rule 1: Every dimension must be an int or float [...] otherwise raise ValueError

Test (helpers and imports of the file are in `suites/hplus/task181/test_hplus.py`):

```python
def test_rule01_dimension_that_is_not_a_number_raises_value_error():
    """Rule 1: Every dimension must be an int or float [...] otherwise raise ValueError"""
    with pytest.raises(ValueError):
        Circle("2")
    with pytest.raises(ValueError):
        Square(None)
    with pytest.raises(ValueError):
        Rectangle(4, [3])
```

## 8. task140, `test_rule08_empty_list_raises_value_error`

Description of the task:

```text
"max_subarray(nums: list[int]) -> tuple[int, int, int] finds the contiguous non-empty subarray of nums with the largest sum and returns (max_sum, start, end) where start and end are inclusive 0-based indices; handles negatives and all-negative arrays (the max may be a single element); tie-break when several subarrays share the maximum sum is smallest start index, then smallest end index (shortest); raises ValueError if nums is empty. Example: max_subarray([-2,1,-3,4,-1,2,1,-5,4]) -> (6, 3, 6)."
```

Rule of the test. rule 8: raises ValueError if nums is empty

Test (helpers and imports of the file are in `suites/hplus/task140/test_hplus.py`):

```python
def test_rule08_empty_list_raises_value_error():
    """Rule 8: raises ValueError if nums is empty"""
    with pytest.raises(ValueError):
        max_subarray([])
```

## 9. task217, `test_rule26_name_of_an_async_def_is_def`

Description of the task:

```text
"shadowed_builtins(source: str) -> list[tuple[int, str, str]] parses a string of Python source with the ast module and returns a tuple (line, name, kind) for every place where a name that is a builtin is bound, where line is the 1-based line on which the bound name itself appears (so in a multiline unpacking target or a multiline import each name reports its own line) and a name is a builtin when it is an attribute of the builtins module (name in dir(builtins)). Names starting with an underscore never count. Every binding occurrence is reported separately, so a name bound twice gives two tuples. kind is one of: 'assign' for a plain name that is a target of =, of an annotated assignment (with or without a value), of an augmented assignment, of the walrus operator, or of the as clause of a with item or an except handler, including names inside tuple, list, and starred unpacking targets; 'param' for every parameter of a def, async def, or lambda, including positional-only, keyword-only, *args, and **kwargs names; 'def' for the name of a def or async def; 'class' for the name of a class; 'import' for the name that an import statement binds, which is the alias when as is used, the first dotted component for import a.b, and the imported name for from m import x (from m import * binds nothing); 'for' for every plain name in the target of a for or async for statement or of a comprehension. Attribute targets such as self.list = 1 and subscript targets such as d['list'] = 1 do not count, and del, global, and nonlocal statements bind nothing. Code inside functions, classes, and nested blocks is inspected in the same way. The result is sorted by (line, name, kind). has_shadowing(source: str) -> bool returns True when the list is not empty. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: shadowed_builtins('import json as list\\ndef id(input, _len):\\n    self.max = 3\\n    for str in input:\\n        sum = 0\\n    return sum\\n') -> [(1, 'list', 'import'), (2, 'id', 'def'), (2, 'input', 'param'), (4, 'str', 'for'), (5, 'sum', 'assign')] because _len starts with an underscore and self.max is an attribute target."
```

Rule of the test. rule 26: 'def' for the name of a [...] or async def

Test (helpers and imports of the file are in `suites/hplus/task217/test_hplus.py`):

```python
def test_rule26_name_of_an_async_def_is_def():
    """Rule 26: 'def' for the name of a [...] or async def"""
    assert shadowed_builtins("async def abs():\n    pass\n") == [(1, "abs", "def")]
    assert shadowed_builtins("x = 0\nasync def hash(y):\n    return y\n") == [(2, "hash", "def")]
```

## 10. task353, `test_rule23_read_gives_version_order_when_the_scan_order_differs`

Description of the task:

```text
"Implement class VersionConflict(RuntimeError) and class EventStore(conn) that creates, if absent, the table events(seq INTEGER PRIMARY KEY AUTOINCREMENT, stream TEXT NOT NULL, type TEXT NOT NULL, payload TEXT NOT NULL, version INTEGER NOT NULL, recorded_at INTEGER NOT NULL) with a unique index on (stream, version). append(stream: str, type: str, payload: dict, now: int, expected_version: int | None = None) -> int computes the current version of the stream as the number of its events, raises VersionConflict without writing when expected_version is given and differs from it, encodes the payload with json.dumps(payload, sort_keys=True) (a payload that is not a dict or is not JSON-serializable raises TypeError before any write), inserts the event with version current + 1, commits, and returns the new version; it commits only when the connection had no open transaction when append was called, and inside a caller transaction it works through a savepoint, leaves that transaction open, and a conflict or failure undoes only its own write; empty stream or type raises ValueError. read(stream, from_version: int = 1) -> list of (version, type, payload dict) with version >= from_version in version order. version(stream) -> int (0 for an unknown stream). project(stream, reducer, initial) folds the events in order with reducer(state, type, payload) and returns the final state. streams() -> sorted list of distinct stream names. The constructor creates its tables and commits only when the connection had no transaction open; inside a caller transaction it leaves that transaction open. Example: append('acct-1', 'opened', {}, 1) == 1; append('acct-1', 'deposited', {'amount': 5}, 2, expected_version=1) == 2; append('acct-1', 'x', {}, 3, expected_version=1) raises VersionConflict; project('acct-1', lambda s, t, p: s + p.get('amount', 0), 0) == 5."
```

Rule of the test. rule 23: in version order

Test (helpers and imports of the file are in `suites/hplus/task353/test_hplus.py`):

```python
def test_rule23_read_gives_version_order_when_the_scan_order_differs():
    """Rule 23: in version order"""
    conn = sqlite3.connect(":memory:")
    s = EventStore(conn)
    for step, kind in enumerate(("made", "paid", "sent", "done")):
        s.append("order-9", kind, {"step": step}, 100 + step)
    # SQLite leaves the order of a SELECT without ORDER BY open; this setting reverses it.
    conn.execute("PRAGMA reverse_unordered_selects = ON")
    assert [event[0] for event in s.read("order-9")] == [1, 2, 3, 4]
    assert [event[1] for event in s.read("order-9", 2)] == ["paid", "sent", "done"]
```

## 11. task277, `test_rule16_empty_paths_list_gives_only_the_magic_bytes`

Description of the task:

```text
"Implement class ArchiveError(ValueError), pack(paths: list[str], root: str, out: str) -> int, unpack(archive: str, dest: str) -> list[str], and list_archive(archive: str) -> list[tuple[str, int]]. The archive format is: the four magic bytes b'SAR1', then one entry per file consisting of a 2-byte big-endian length of the UTF-8 encoded relative path, the path bytes, an 8-byte big-endian content size, a 4-byte big-endian zlib.crc32 of the content, and the raw content. pack takes absolute or relative file paths located under root, stores each under its path relative to root with '/' separators, writes the entries sorted by that relative path, and returns the number of entries; a path outside root or a path that is not a regular file raises ArchiveError, and an empty paths list produces an archive with only the magic bytes. unpack reads the archive, verifies the magic bytes, and for each entry checks the CRC and the path (a path containing a '..' segment, starting with '/', or empty raises ArchiveError) before writing the file under dest, creating parent directories; on any error the offending entry and all later entries are not written, earlier entries stay written, and ArchiveError is raised; a truncated archive raises ArchiveError. A path that is not valid UTF-8 raises ArchiveError from both unpack and list_archive. unpack returns the relative paths written in archive order. list_archive returns (path, size) pairs in archive order without writing anything and raises ArchiveError for bad magic or truncation. Example: packing a.txt holding b'hi' and d/b.txt holding b'xyz' and then unpacking yields byte-identical files, and list_archive returns [('a.txt', 2), ('d/b.txt', 3)]."
```

Rule of the test. rule 16: an empty paths list produces an archive with only the magic bytes

Test (helpers and imports of the file are in `suites/hplus/task277/test_hplus.py`):

```python
def test_rule16_empty_paths_list_gives_only_the_magic_bytes(tmp_path):
    """Rule 16: an empty paths list produces an archive with only the magic bytes"""
    root = tmp_path / "root"
    root.mkdir()
    (root / "unused.txt").write_bytes(b"u")
    archive = tmp_path / "none.sar"
    pack([], str(root), str(archive))
    assert archive.read_bytes() == b"SAR1"
```

## 12. task369, `test_rule05_infinity_is_rejected`

Description of the task:

```text
"Implement class LoginThrottle(base_delay: float = 1.0, factor: float = 2.0, max_delay: float = 300.0, ip_limit: int = 20, ip_window: float = 3600.0). base_delay, factor, max_delay, and ip_window must be finite positive int or float values (bool, NaN, and infinity are rejected) and ip_limit a positive int (bool excluded); otherwise ValueError. State is kept per (user, ip) pair and per ip. record_failure(user: str, ip: str, now: float) -> float appends the failure and returns the delay that now applies to the pair: 0.0 after the first failure, and otherwise min(max_delay, base_delay * factor ** (failures - 2)), computed so that a long failure history returns max_delay rather than overflowing, so the second failure yields base_delay; it also appends now to the ip's failure history. allowed(user, ip, now) -> bool returns False when now < last_failure_time + delay for the pair, and also False for every user from an ip that has ip_limit or more failures within the last ip_window seconds (failures with time > now - ip_window); otherwise True. record_success(user, ip) clears the pair's failure history only. delay_for(user, ip) -> float returns the current delay of the pair (0.0 when no failures). Times are plain floats passed by the caller; no clock is read. Empty user or ip raises ValueError. Example: with the defaults, record_failure returns 0.0, 1.0, 2.0, 4.0, 8.0 for five consecutive failures at time 0, allowed at time 7.9 after the fifth is False and at time 8.0 is True, and after twenty failures from one ip within an hour, allowed('other', ip, now) is False."
```

Rule of the test. rule 5: and infinity are rejected

Test (helpers and imports of the file are in `suites/hplus/task369/test_hplus.py`):

```python
def test_rule05_infinity_is_rejected():
    """Rule 5: and infinity are rejected"""
    with pytest.raises(ValueError):
        LoginThrottle(factor=float("inf"))
    with pytest.raises(ValueError):
        LoginThrottle(max_delay=float("inf"))
```

## 13. task356, `test_rule08_shard_index_from_sha256_modulo_shard_count`

Description of the task:

```text
"Implement class ShardRouter(connections: dict[str, sqlite3.Connection], table: str). connections maps shard names to connections and must be non-empty (ValueError otherwise); shard names are sorted once and kept in that order; table is validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and created on every shard as (key TEXT PRIMARY KEY, value TEXT NOT NULL) if absent. shard_for(key: str) -> str returns the shard at index (first 4 bytes of hashlib.sha256 of the UTF-8 key as a big-endian integer) modulo the number of shards in the sorted order; keys must be non-empty str (ValueError otherwise). put(key, value: str) upserts into the routed shard and commits (non-str value raises TypeError); get(key) -> value or None; delete(key) -> bool; counts() -> dict shard name -> row count; keys() -> sorted list of all keys across shards. rebalance(new_connections: dict) -> ShardRouter builds a router over the new connections and the same table, copies every row into its new shard, and returns the new router without modifying the old shards; new_connections must not contain any connection object of the old router (ValueError before any copy otherwise). Example: with shards 'a' and 'b', 200 keys 'k0' .. 'k199' land on both shards, get returns what put stored for every key, and after rebalance to three shards every key is still found and the new counts sum to 200."
```

Rule of the test. rule 8: returns the shard at index ([...] hashlib.sha256 of the [...] key [...]) modulo the number of shards

Test (helpers and imports of the file are in `suites/hplus/task356/test_hplus.py`):

```python
def test_rule08_shard_index_from_sha256_modulo_shard_count():
    """Rule 8: returns the shard at index ([...] hashlib.sha256 of the [...] key [...]) modulo the number of shards"""
    names = ("east", "low", "mid", "top", "west")
    router = ShardRouter(shards(*names), "kv")
    for key in ("invoice-17", "user:42", "Session 3", "zebra", "tmp_0001", "A"):
        assert router.shard_for(key) == stated_shard(names, key)
```

## 14. task188, `test_rule19_dunder_methods_are_inspected`

Description of the task:

```text
"find_untyped_functions(source: str) -> list[tuple[str, int]] parses a string of Python source with the ast module and returns, for every function definition that is missing at least one required annotation, a tuple (function_name, lineno) where lineno is the 1-based line of the def/async def. A function is fully annotated only when it has a return annotation (the `-> T` after the parameter list) AND every one of its parameters is annotated, counting positional-only parameters, ordinary parameters, keyword-only parameters, the *args parameter, and the **kwargs parameter. The single exception is that the FIRST positional parameter of a method (a function defined directly in a class body) is exempt when it is named exactly `self` or `cls`; this exemption never applies to module-level functions or to functions nested inside other functions. Parameters that have default values still require annotations. Every def and async def is inspected, including methods, dunder methods, and nested inner functions; lambdas are ignored. A function is reported at most once even if several annotations are missing. Detection is by real parsing, so text inside strings or comments is irrelevant. The result is sorted ascending by (lineno, function_name). Raise ValueError if source is not valid Python (ast.parse raises SyntaxError). Example: find_untyped_functions('def add(a, b):\\n    return a + b\\ndef mul(a: int, b: int) -> int:\\n    return a * b') -> [('add', 1)] because add lacks parameter and return annotations while mul is fully annotated."
title: Missing Type Annotation Detector
```

Rule of the test. rule 19: dunder methods

Test (helpers and imports of the file are in `suites/hplus/task188/test_hplus.py`):

```python
def test_rule19_dunder_methods_are_inspected():
    """Rule 19: dunder methods"""
    src = (
        "class Point:\n"
        "    def __init__(self, x, y) -> None:\n"
        "        self.x = x\n"
        "    def __repr__(self):\n"
        "        return 'Point'\n"
    )
    assert find_untyped_functions(src) == [("__init__", 2), ("__repr__", 4)]
```

## 15. task356, `test_rule28_rebalance_rejects_a_connection_of_the_old_router`

Description of the task:

```text
"Implement class ShardRouter(connections: dict[str, sqlite3.Connection], table: str). connections maps shard names to connections and must be non-empty (ValueError otherwise); shard names are sorted once and kept in that order; table is validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and created on every shard as (key TEXT PRIMARY KEY, value TEXT NOT NULL) if absent. shard_for(key: str) -> str returns the shard at index (first 4 bytes of hashlib.sha256 of the UTF-8 key as a big-endian integer) modulo the number of shards in the sorted order; keys must be non-empty str (ValueError otherwise). put(key, value: str) upserts into the routed shard and commits (non-str value raises TypeError); get(key) -> value or None; delete(key) -> bool; counts() -> dict shard name -> row count; keys() -> sorted list of all keys across shards. rebalance(new_connections: dict) -> ShardRouter builds a router over the new connections and the same table, copies every row into its new shard, and returns the new router without modifying the old shards; new_connections must not contain any connection object of the old router (ValueError before any copy otherwise). Example: with shards 'a' and 'b', 200 keys 'k0' .. 'k199' land on both shards, get returns what put stored for every key, and after rebalance to three shards every key is still found and the new counts sum to 200."
```

Rule of the test. rule 28: new_connections must not contain any connection object of the old router (ValueError [...] otherwise)

Test (helpers and imports of the file are in `suites/hplus/task356/test_hplus.py`):

```python
def test_rule28_rebalance_rejects_a_connection_of_the_old_router():
    """Rule 28: new_connections must not contain any connection object of the old router (ValueError [...] otherwise)"""
    old = shards("a", "b")
    router = ShardRouter(old, "kv")
    router.put("k", "v")
    with pytest.raises(ValueError):
        router.rebalance({"x": sqlite3.connect(":memory:"), "y": old["b"]})
    with pytest.raises(ValueError):
        router.rebalance({"only": old["a"]})
```

## 16. task337, `test_rule16_random_randint_without_seed_is_reported`

Description of the task:

```text
"Implement flaky_signals(source: str) -> list[tuple[int, str, str]]. Parse source with ast and examine every test function, meaning a def or async def whose name starts with test_ at module level or directly inside a class (qualified as Class.test_name). Walk every node inside the test body, including nested blocks, lambda expressions, and the bodies of nested classes, but not nested function definitions (def or async def, including the methods of a nested class), and report (line, test_name, signal) for: signal 'sleep' when a call's callee is the attribute sleep on the name time or asyncio; signal 'random' when a call's callee is the attribute random, randint, choice, or shuffle on the name random and no call to random.seed appears earlier in the same test body (earlier meaning a smaller line number); signal 'clock' when a call's callee is time.time, datetime.now, datetime.utcnow, or date.today (the attribute name on the exact name time, datetime, or date); signal 'network' when a call's callee is requests.get, urllib.request.urlopen, or socket.create_connection; signal 'order' when a for loop iterates directly over a set literal or over a call to the name set. The list is sorted by line then signal. Invalid source raises SyntaxError; non-str source raises TypeError. Example: a test test_x that calls time.sleep(1) on line 3 gives [(3, 'test_x', 'sleep')], and a test that calls random.seed(1) on line 3 and random.random() on line 4 gives []."
```

Rule of the test. rule 16: randint

Test (helpers and imports of the file are in `suites/hplus/task337/test_hplus.py`):

```python
def test_rule16_random_randint_without_seed_is_reported():
    """Rule 16: randint"""
    source = "def test_q():\n    low = 10\n    n = random.randint(low, 20)\n"
    assert flaky_signals(source) == [(3, "test_q", "random")]
```

## 17. task359, `test_rule18_stored_string_with_a_field_that_is_not_hex_raises_value_error`

Description of the task:

```text
"Implement hash_password(password: str, scheme: str = 'pbkdf2-sha256', iterations: int = 200000, salt: bytes | None = None, rng=None) -> str, verify_password(password: str, stored: str) -> bool, needs_rehash(stored: str, iterations: int = 200000) -> bool, and verify_and_upgrade(password: str, stored: str, iterations: int = 200000, rng=None) -> tuple[bool, str | None]. The only supported scheme is 'pbkdf2-sha256' (ValueError for any other). hash_password derives a 32-byte key with hashlib.pbkdf2_hmac('sha256', password UTF-8, salt, iterations) and returns 'pbkdf2-sha256$' + str(iterations) + '$' + salt hex + '$' + key hex; when salt is None it uses 16 bytes from rng(16), where rng defaults to secrets.token_bytes. An empty password raises ValueError; iterations below 1000 (or bool) raises ValueError; a non-bytes salt (bytearray included) raises TypeError. verify_password parses the stored string (exactly four dollar-separated fields with the known scheme, an integer iteration count, and valid hex; ValueError otherwise), recomputes the key with the stored salt and iterations, and compares with hmac.compare_digest. needs_rehash returns True when the stored iteration count is lower than iterations. verify_and_upgrade returns (False, None) when verification fails, (True, None) when it succeeds and no rehash is needed, and (True, new_stored) with a fresh salt from rng at the target iterations otherwise. Example: h = hash_password('pw', iterations=100000, salt=bytes(16)); verify_password('pw', h) is True; needs_rehash(h) is True; verify_and_upgrade('pw', h, rng=lambda n: b'\\x01' * n)[1] starts with 'pbkdf2-sha256$200000$' + '01' * 16."
```

Rule of the test. rule 18: and valid hex; ValueError otherwise

Test (helpers and imports of the file are in `suites/hplus/task359/test_hplus.py`):

```python
def test_rule18_stored_string_with_a_field_that_is_not_hex_raises_value_error():
    """Rule 18: and valid hex; ValueError otherwise"""
    good = hash_password("pw", iterations=1000, salt=b"\x18" * 16)
    scheme, count, salt_hex, key_hex = good.split("$")
    with pytest.raises(ValueError):
        verify_password("pw", "$".join((scheme, count, salt_hex, "xy" + key_hex[2:])))
    with pytest.raises(ValueError):
        verify_password("pw", "$".join((scheme, count, "0g" + salt_hex[2:], key_hex)))
```

## 18. task346, `test_rule28_import_is_committed_at_the_end`

Description of the task:

```text
"Implement export_table(conn, table: str) -> dict, import_table(conn, table: str, data: dict, mode: str = 'append') -> int, and round_trip(source_conn, dest_conn, table: str) -> int. Identifiers are validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and rendered inside double quotes. export_table returns {'columns': list of (name, declared type) from PRAGMA table_info in column order, 'rows': list of lists in rowid order}; a table that does not exist raises ValueError. import_table takes a dict with the same shape: when the table does not exist it is created with the given columns and types; column names must be str and are validated like other identifiers; a declared type must be a str that is empty or starts with a letter or underscore, continues with letters, digits, underscores, and spaces, and may end with one or two integers in parentheses, and it is rendered as given (ValueError before any write otherwise); when it exists, its column names must equal the data's names in order (ValueError otherwise); every row must have exactly one value per column (ValueError before any write); mode 'append' inserts the rows, 'replace' deletes existing rows first, 'fail' raises ValueError when the table already holds at least one row; any other mode raises ValueError; the whole call runs in one transaction so that a failing insert leaves nothing written; the return value is the number of rows inserted. round_trip exports from source_conn and imports into dest_conn with mode 'replace', returning the row count. import_table runs inside one transaction that is committed at the end and rolled back on failure. When the connection already has a transaction open when the method is called, the work runs inside a savepoint: on success the savepoint is released and the transaction stays open for the caller to commit; on failure only this call's changes are undone and the caller's earlier uncommitted work is kept. Example: a source table t(id INTEGER, name TEXT) with two rows exports to {'columns': [('id', 'INTEGER'), ('name', 'TEXT')], 'rows': [[1, 'a'], [2, 'b']]}, and importing that into an empty connection yields an equal export."
```

Rule of the test. rule 28: import_table runs inside one transaction that is committed at the end

Test (helpers and imports of the file are in `suites/hplus/task346/test_hplus.py`):

```python
def test_rule28_import_is_committed_at_the_end(tmp_path):
    """Rule 28: import_table runs inside one transaction that is committed at the end"""
    path = str(tmp_path / "ledger.db")
    conn = sqlite3.connect(path)
    data = {"columns": [("entry", "TEXT"), ("amount", "INTEGER")], "rows": [["rent", 900], ["food", 310]]}
    import_table(conn, "ledger", data)
    other = sqlite3.connect(path)
    assert sorted(other.execute("SELECT entry, amount FROM ledger").fetchall()) == [("food", 310), ("rent", 900)]
    other.close()
    conn.close()
```

## 19. task290, `test_rule07_add_rejects_a_delta_that_is_not_a_number`

Description of the task:

```text
"Implement class SegmentTree(values: list[int | float]) that supports range sums with point updates. values must be a non-empty list (ValueError otherwise) of numbers (TypeError for a non-number, bool included). n is len(values). set(index: int, value) replaces one element; add(index: int, delta) adds to one element; a value or delta that is not a number (bool included) raises TypeError; get(index) returns the current element; query(lo: int, hi: int) returns the sum of the elements with indices lo <= i < hi, so query(0, n) equals the total and query(k, k) is 0. lowest_prefix(target) returns the smallest index i such that the sum of elements 0 .. i inclusive is >= target, or -1 when the total is smaller than target; it assumes all elements are non-negative and must descend the tree in O(log n) rather than scan. set, add, and get raise IndexError for an index outside 0 .. n-1 (negative indices are not accepted) and for an index that is not an int or is a bool; query raises ValueError when lo or hi is not an int or is a bool, when lo > hi, or when lo < 0 or hi > n. The tree is built in O(n) and every operation runs in O(log n); a test performs 100,000 mixed operations on 50,000 elements within 2 seconds. Property total returns the sum of all elements. Example: t = SegmentTree([1, 3, 5, 7]); t.query(1, 3) == 8; t.set(1, 10); t.query(0, 4) == 23; t.lowest_prefix(11) == 1; t.lowest_prefix(24) == -1."
```

Rule of the test. rule 7: or delta that is not a number [...] raises TypeError

Test (helpers and imports of the file are in `suites/hplus/task290/test_hplus.py`):

```python
def test_rule07_add_rejects_a_delta_that_is_not_a_number():
    """Rule 7: or delta that is not a number [...] raises TypeError"""

    class Marker:
        def __radd__(self, other):
            return other

    t = SegmentTree([6, 7, 8])
    with pytest.raises(TypeError):
        t.add(1, Marker())
    with pytest.raises(TypeError):
        t.add(0, None)
```

## 20. task304, `test_rule13_equal_digits_side_by_side_are_appended_once`

Description of the task:

```text
"Implement soundex(name: str) -> str and same_sound(a: str, b: str) -> bool following American Soundex. Only ASCII letters are considered; every other character is ignored. The code starts with the first letter, uppercased. The remaining letters are mapped to digits: B F P V to 1, C G J K Q S X Z to 2, D T to 3, L to 4, M N to 5, R to 6, and the vowels A E I O U plus Y H W have no digit. Walk the letters after the first and append a letter's digit unless it equals the digit most recently appended, where two letters with the same digit separated only by H or W are treated as adjacent (the second is dropped) while two letters with the same digit separated by a vowel or Y are both kept; the first letter's own digit counts as the most recently appended digit at the start, so a second letter with the same digit as the first is dropped. Stop after three digits; pad with zeros to a total length of four. A name with no ASCII letters raises ValueError; non-str input raises TypeError. same_sound returns True when both codes are equal. Example: soundex('Robert') == 'R163', soundex('Rupert') == 'R163', soundex('Rubin') == 'R150', soundex('Ashcraft') == 'A261', soundex('Tymczak') == 'T522', soundex('Pfister') == 'P236', soundex('Honeyman') == 'H555'."
```

Rule of the test. rule 13: append a letter's digit unless it equals the digit most recently appended

Test (helpers and imports of the file are in `suites/hplus/task304/test_hplus.py`):

```python
def test_rule13_equal_digits_side_by_side_are_appended_once():
    """Rule 13: append a letter's digit unless it equals the digit most recently appended"""
    assert soundex("Jackson") == "J250"
    assert soundex("Hutton") == "H350"
```

## 21. task307, `test_rule09_numeric_identifiers_are_int_and_the_others_str`

Description of the task:

```text
"Implement parse_semver(text: str) -> tuple, compare(a: str, b: str) -> int, sort_versions(versions: list[str]) -> list[str], and satisfies(version: str, minimum: str) -> bool following Semantic Versioning 2.0.0. A version is MAJOR.MINOR.PATCH where each part is a non-negative integer without leading zeros (a single 0 is allowed), optionally followed by '-' and a pre-release of dot-separated identifiers and optionally '+' and build metadata of dot-separated identifiers; identifiers contain only ASCII letters, digits, and hyphens and are never empty, and a numeric pre-release identifier must not have leading zeros. parse_semver returns (major, minor, patch, prerelease, build) where prerelease is a tuple of identifiers, numeric ones converted to int and the others kept as str, and build is the raw string after '+' or ''. Anything else, including leading or trailing whitespace (a trailing newline included), a leading 'v', or digits outside ASCII 0-9, raises ValueError; non-str input raises TypeError. sort_versions validates every element with parse_semver first, so a list holding one invalid version raises ValueError too. compare returns -1, 0, or 1 by precedence: major, minor, patch numerically; a version with a pre-release has lower precedence than the same version without; pre-release identifiers compare left to right, two numeric ones numerically, a numeric one lower than an alphanumeric one, two alphanumeric ones by ASCII order, and when all shared identifiers are equal the shorter list is lower; build metadata never affects precedence. sort_versions returns a new list sorted ascending by precedence, keeping input order for equal precedence. satisfies returns compare(version, minimum) >= 0. Example: compare('1.0.0-alpha', '1.0.0') == -1, compare('1.0.0-alpha.1', '1.0.0-alpha.beta') == -1, compare('1.0.0-beta.11', '1.0.0-rc.1') == -1, compare('1.0.0+build.7', '1.0.0') == 0, sort_versions(['1.0.0', '1.0.0-rc.1', '0.9.9']) == ['0.9.9', '1.0.0-rc.1', '1.0.0']."
```

Rule of the test. rule 9: numeric ones converted to int and the others kept as str

Test (helpers and imports of the file are in `suites/hplus/task307/test_hplus.py`):

```python
def test_rule09_numeric_identifiers_are_int_and_the_others_str():
    """Rule 9: numeric ones converted to int and the others kept as str"""
    assert parse_semver("2.1.0-rc.12") == (2, 1, 0, ("rc", 12), "")
    assert parse_semver("0.3.0-7") == (0, 3, 0, (7,), "")
    assert parse_semver("4.5.6-10.b.0.x9") == (4, 5, 6, (10, "b", 0, "x9"), "")
```

## 22. task285, `test_rule08_upper_rank_is_rounded_up`

Description of the task:

```text
"Implement bootstrap_ci(sample: list[float], statistic: Callable[[list[float]], float], n_resamples: int = 1000, confidence: float = 0.95, rng: random.Random | None = None) -> tuple[float, float]. The function draws n_resamples resamples, each produced by one call rng.choices(sample, k=len(sample)) in order, computes statistic on each resample, sorts the n_resamples results ascending, and returns the percentile interval (lower, upper) where lower is the value at nearest rank ceil(alpha / 2 * n_resamples) and upper is the value at nearest rank ceil((1 - alpha / 2) * n_resamples), with alpha = 1 - confidence and ranks counted from 1 (rank r is index r - 1); the product is rounded to 9 decimal places before ceil so that a floating point residue such as 5.000000000000004 counts as rank 5; a rank below 1 is treated as 1. rng defaults to random.Random(0) when None, so results are reproducible. Errors: sample must be a list, so an empty sample or a tuple or other non-list raises ValueError; n_resamples must be an int that is not a bool, so n_resamples < 1, a bool, or a non-int raises ValueError; confidence not strictly between 0 and 1 raises ValueError; a non-callable statistic raises TypeError; an exception raised by statistic propagates unchanged. Also implement bootstrap_se(sample, statistic, n_resamples=1000, rng=None) -> float, the population standard deviation of the same resampled statistics (statistics.pstdev), with the same validation. Example: bootstrap_ci([1, 2, 3, 4, 5], statistics.mean, n_resamples=200, confidence=0.9, rng=random.Random(0)) returns (lower, upper) with lower < 3.0 < upper, and calling it twice with random.Random(0) gives identical tuples."
```

Rule of the test. rule 8: upper is the value at nearest rank ceil((1 - alpha / 2) * n_resamples)

Test (helpers and imports of the file are in `suites/hplus/task285/test_hplus.py`):

```python
def test_rule08_upper_rank_is_rounded_up():
    """Rule 08: upper is the value at nearest rank ceil((1 - alpha / 2) * n_resamples)"""
    # products 28.5, 37.5 and 22.5 give the ranks 29, 38 and 23
    for n, confidence, rank in ((30, 0.9, 29), (50, 0.5, 38), (25, 0.8, 23)):
        _, upper = bootstrap_ci(VALUES, statistics.fmean, n_resamples=n, confidence=confidence, rng=random.Random(21))
        assert upper == sorted_means(n, 21)[rank - 1]
```

## 23. task389, `test_rule03_cancel_returns_none`

Description of the task:

```text
"Implement class OperationCancelled(RuntimeError), class CancellationToken, and class TokenPool. CancellationToken() starts not cancelled; cancel() -> None marks it cancelled and may be called any number of times; the property is_cancelled -> bool reports the flag; check() -> None returns None while not cancelled and raises OperationCancelled once cancelled. TokenPool(workers: int) raises ValueError unless workers is an int (a bool does not count) greater than 0, and starts that many worker threads at construction. submit(fn: Callable[[CancellationToken], Any], token: CancellationToken) -> concurrent.futures.Future raises TypeError when fn is not callable or token is not a CancellationToken, raises RuntimeError after shutdown has been called, and otherwise queues the job and returns a Future. Jobs start in submission order as workers become free. When a worker picks up a job whose token is already cancelled, fn is never called and the future fails with OperationCancelled. Otherwise the worker calls fn(token) and sets the return value as the future result, or sets any exception fn raises as the future exception; fn is expected to call token.check() at safe points so that cancellation stops it. cancel_all() -> None calls cancel() on the token of every job that has been submitted and has not finished, whether it is running or still queued; tokens of finished jobs are left alone, and a job counts as finished before its future is completed, so a done callback that calls cancel_all does not cancel its own token. A future cancelled through Future.cancel() before its job starts is skipped by the worker (set_running_or_notify_cancel), and fn never runs for it. shutdown(wait: bool = True) -> None stops accepting jobs, lets the workers finish every job already queued, and, when wait is True, joins the worker threads before returning; calling shutdown again does nothing. Example: with pool = TokenPool(2) and token = CancellationToken(), pool.submit(lambda t: 6 * 7, token).result() returns 42; if instead a token is cancelled before its queued job starts, that job's future raises OperationCancelled from result() and fn is never called."
```

Rule of the test. rule 3: cancel() -> None

Test (helpers and imports of the file are in `suites/hplus/task389/test_hplus.py`):

```python
def test_rule03_cancel_returns_none():
    """Rule 3: cancel() -> None"""
    assert CancellationToken().cancel() is None
```

## 24. task240, `test_rule01_store_without_token_bytes_draws_its_own_tokens`

Description of the task:

```text
"Implement class SessionStore(ttl_seconds: float, token_bytes=None) where token_bytes(n: int) -> bytes defaults to secrets.token_bytes; ttl_seconds must be a finite int or float greater than 0 (bool, NaN, and infinity are rejected) else ValueError. All times are floats passed explicitly; the store never reads a clock. create(user_id, now: float) -> str draws 24 random bytes with token_bytes(24) and returns the token base64.urlsafe_b64encode(raw).decode() with trailing '=' removed (32 characters). The store keeps only hashlib.sha256(token.encode()).hexdigest() as the key of its internal dict self._sessions, mapping to a dict with keys user_id and expires_at = now + ttl_seconds; the plain token is never stored. A session is expired when now >= expires_at. get_user(token, now) -> user_id, or None when the token is unknown or expired; an expired session found this way is removed. rotate(token, now) -> str creates a new token for the same user_id with expires_at = now + ttl_seconds, removes the old session immediately, and raises KeyError when token is unknown or expired. revoke(token) -> bool removes the session and returns whether it existed. revoke_all(user_id) -> int removes every session of that user and returns the count. active_count(now) -> int removes every expired session and returns the number remaining. Example: with ttl 10 and token_bytes returning b'\\x00' * 24, s.create('u1', 100.0) returns 'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'; s.get_user(that token, 109.9) returns 'u1'; s.get_user(that token, 110.0) returns None."
```

Rule of the test. rule 1: token_bytes(n: int) -> bytes defaults to secrets.token_bytes

Test (helpers and imports of the file are in `suites/hplus/task240/test_hplus.py`):

```python
def test_rule01_store_without_token_bytes_draws_its_own_tokens():
    """Rule 1: token_bytes(n: int) -> bytes defaults to secrets.token_bytes"""
    for store in (SessionStore(30), SessionStore(30, token_bytes=None)):
        first = store.create("ann", 1.0)
        second = store.create("bob", 1.0)
        assert first != second
        assert store.get_user(first, 2.0) == "ann"
        assert store.get_user(second, 2.0) == "bob"
```

## 25. task224, `test_rule09_key_of_changes_that_is_no_identifier_raises_value_error`

Description of the task:

```text
"update_with_version(conn: sqlite3.Connection, table: str, row_id: int, changes: dict, expected_version: int) -> int performs an optimistic concurrency update on an existing sqlite3 table that has an integer primary key column named id and an integer column named version. It runs a single UPDATE that sets every column named in changes to its value and sets version to version + 1, restricted to the row WHERE id = row_id AND version = expected_version, commits, and returns the new version, which is expected_version + 1. All values, row_id, and expected_version are bound parameters. Before any write: the table name and every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError; an empty changes dict raises ValueError; changes containing the key 'id' or the key 'version' raises ValueError. When the UPDATE matches no row the function checks whether a row with that id exists: if it exists with a different version the function raises StaleVersionError, a class defined in the module as a subclass of RuntimeError; if no row has that id the function raises KeyError. In every error case the table is left unchanged, and changes the caller made earlier in a still open transaction on conn are kept rather than rolled back (the function undoes only its own statement, for example with a SAVEPOINT). An SQL error raised by the UPDATE itself (for example an unknown column) propagates after the savepoint is released, so no savepoint or transaction that the call opened is left behind. The call commits only when the connection had no transaction open; inside a caller transaction it leaves that transaction open with only its own statement applied. Example: table docs(id INTEGER PRIMARY KEY, title TEXT, version INTEGER) holds (1, 'draft', 3); update_with_version(conn, 'docs', 1, {'title': 'final'}, 3) returns 4 and the row becomes (1, 'final', 4); calling update_with_version(conn, 'docs', 1, {'title': 'again'}, 3) afterwards raises StaleVersionError and the row stays (1, 'final', 4); update_with_version(conn, 'docs', 9, {'title': 'x'}, 1) raises KeyError."
```

Rule of the test. rule 9: every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError

Test (helpers and imports of the file are in `suites/hplus/task224/test_hplus.py`):

```python
def test_rule09_key_of_changes_that_is_no_identifier_raises_value_error():
    """Rule 9: every key of changes must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the function raises ValueError"""
    for key in ("bad-name", "9lives", "na me"):
        conn = make_items()
        with pytest.raises(ValueError):
            update_with_version(conn, "items", 4, {key: "v"}, 2)
    conn = make_items()
    with pytest.raises(ValueError):
        update_with_version(conn, "items", 4, {"name": "nut", "qty;": 1}, 2)
```

## 26. task275, `test_rule31_unterminated_string_raises`

Description of the task:

```text
"Implement class TomlError(ValueError) and parse_toml(text: str) -> dict for this subset of TOML without using tomllib. Lines are processed in order; a '#' outside a string starts a comment; blank lines are ignored. A table header '[a.b]' selects the nested dict a -> b for the following keys, creating intermediate dicts; a key line 'key = value' assigns into the current table, where key is a bare key of letters, digits, '-', and '_', or a dotted key 'a.b' that nests. Values: a basic string in double quotes with the escapes \\\\, \\\", \\n, and \\t (any other backslash sequence is kept as the two characters); a literal string in single quotes with no escapes; an integer with optional sign and underscores between digits; a float with a decimal point or an exponent; true or false; an array in square brackets of scalars of one kind, which may span several lines and may end with a trailing comma; commas and square brackets inside the strings of an array are part of the strings. Errors raise TomlError with the 1-based line number in the message: a key defined twice, a table header repeated, a line without '=', an unterminated string, a value that matches no form, an array mixing kinds (int and float count as different kinds), and an unterminated array at end of text. Example: parse_toml('[server]\\nhost = \"h\"\\nports = [80, 443]\\n') == {'server': {'host': 'h', 'ports': [80, 443]}}."
```

Rule of the test. rule 31: an unterminated string

Test (helpers and imports of the file are in `suites/hplus/task275/test_hplus.py`):

```python
def test_rule31_unterminated_string_raises():
    """Rule 31: an unterminated string"""
    for text in ('title = "never closed\n', "name = 'half\n", 'x = "\n', r'msg = "say \"hi\"'):
        with pytest.raises(TomlError):
            parse_toml(text)
```

## 27. task342, `test_rule37_worked_example`

Description of the task:

```text
"Implement cognitive_complexity(source: str) -> dict[str, int] and functions_over(source: str, limit: int) -> list[str]. Parse source with ast. Score every module-level function and every method of a module-level class (qualified as Class.method), where the nesting level starts at 0 inside the function body. Walking the function body: an if statement adds 1 plus the nesting level, each of its elif branches (an If node that is the only statement in an orelse) adds 1 without nesting, and a final else block adds 1 without nesting; a for, async for, while, or try statement adds 1 plus the nesting level (the try counts once, its except handlers add 1 each without nesting); a with statement adds nothing; the bodies of if, elif, else, for, while, try, except, and with blocks are one nesting level deeper; a nested function or class definition adds 1 plus the nesting level and its body is one level deeper and contributes to the enclosing function's score; a boolean expression adds 1 for each run of equal operators when its operators are read left to right, which is 1 plus the number of operator changes (a and b and c adds 1; a and b or c adds 2); parentheses do not matter, and the operators of a boolean sub-expression that is a direct operand join the same left to right sequence, so (a and b) and c adds 1 and a and (b or c) and d adds 3; a call to the function's own simple name adds 1 per call. functions_over returns the sorted names whose score exceeds limit; limit < 0 (or bool) raises ValueError. Invalid source raises SyntaxError; non-str source raises TypeError. Example: def f(a, b): if a: for x in b: if x: return 1 scores 1 + (1 + 1) + (1 + 2) = 6, and def g(a, b, c): return a and b or c scores 2."
```

Rule of the test. rule 37: Example: def f(a, b): if a: for x in b: if x: return 1 scores 1 + (1 + 1) + (1 + 2) = 6, and def g(a, b, c): return a and b or c scores 2

Test (helpers and imports of the file are in `suites/hplus/task342/test_hplus.py`):

```python
def test_rule37_worked_example():
    """Rule 37: Example: def f(a, b): if a: for x in b: if x: return 1 scores 1 + (1 + 1) + (1 + 2) = 6, and def g(a, b, c): return a and b or c scores 2"""
    assert cognitive_complexity("def g(a, b, c): return a and b or c") == {"g": 2}
```

## 28. task082, `test_rule09_worked_example`

Description of the task:

```text
write_config(path, config) writes an INI-style file from a dict of section->dict (of str keys to str values). Each section is written as a "[section]" header line followed by one "key=value" line per pair (exactly that format, no spaces around '='), then a blank line. Sections are written in insertion order. Raises ValueError if any value contains a line break (either '\n' or '\r'). The file is UTF-8 encoded. Example: write_config("app.ini", {"db": {"host": "localhost"}}) writes "[db]\nhost=localhost\n".
```

Rule of the test. rule 9: Example: write_config("app.ini", {"db": {"host": "localhost"}}) writes "[db]\nhost=localhost\n"

Test (helpers and imports of the file are in `suites/hplus/task082/test_hplus.py`):

```python
def test_rule09_worked_example(tmp_path, monkeypatch):
    r'''Rule 9: Example: write_config("app.ini", {"db": {"host": "localhost"}}) writes "[db]\nhost=localhost\n"'''
    monkeypatch.chdir(tmp_path)
    write_config("app.ini", {"db": {"host": "localhost"}})
    content = (tmp_path / "app.ini").read_text(encoding="utf-8")
    # The example ends the file after the pair. The sentence about the sections
    # asks for a blank line after every section. Both files are accepted.
    assert content in ("[db]\nhost=localhost\n", "[db]\nhost=localhost\n\n")
```

## 29. task239, `test_rule04_symbol_alphabet`

Description of the task:

```text
"Implement generate_password(length: int, classes: tuple[str, ...] = ('lower', 'upper', 'digit', 'symbol'), rng=None) -> str and check_policy(password: str, classes: tuple[str, ...] = ('lower', 'upper', 'digit', 'symbol')) -> list[str]. Class alphabets are lower = 'abcdefghijklmnopqrstuvwxyz', upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', digit = '0123456789', symbol = '!@#$%^&*()-_=+'. rng defaults to secrets.SystemRandom() and must provide choice(sequence) and shuffle(list). generate_password builds the password deterministically from rng as follows: first one character per requested class, in the order the classes are given, each drawn with rng.choice(alphabet_of_that_class); then length - len(classes) characters each drawn with rng.choice(union), where union is the concatenation of the requested class alphabets in the given order; then rng.shuffle on the list of characters; the result is the joined string. Errors: length that is not an int (bool excluded) or is smaller than len(classes) raises ValueError; an empty classes tuple raises ValueError; a class name outside the four raises ValueError; a duplicated class name raises ValueError. check_policy returns the names of the requested classes, in the given order, that have no character in password, so [] means the policy is satisfied; it raises ValueError for an unknown class name, for an empty classes tuple, and for a duplicated class name, the same checks generate_password applies. Example: with an rng whose choice always returns the first element and whose shuffle reverses the list, generate_password(6, ('lower', 'digit'), rng) returns 'aaaa0a', and check_policy('aaaa0a', ('lower', 'digit', 'upper')) returns ['upper']."
```

Rule of the test. rule 4: symbol = '!@#$%^&*()-_=+'

Test (helpers and imports of the file are in `suites/hplus/task239/test_hplus.py`):

```python
def test_rule04_symbol_alphabet():
    """Rule 4: symbol = '!@#$%^&*()-_=+'"""
    alphabet = "!@#$%^&*()-_=+"
    for ch in alphabet:
        assert check_policy(ch, ("symbol",)) == []
    for ch in "?~/.,;:[]{}<>|'\"\\` ":
        assert check_policy(ch, ("symbol",)) == ["symbol"]
    rng = FirstRecorder()
    assert generate_password(2, ("symbol",), rng) == "!!"
    assert rng.seen and all(seq == alphabet for seq in rng.seen)
```

## 30. task346, `test_rule21_fail_mode_raises_when_the_table_holds_rows`

Description of the task:

```text
"Implement export_table(conn, table: str) -> dict, import_table(conn, table: str, data: dict, mode: str = 'append') -> int, and round_trip(source_conn, dest_conn, table: str) -> int. Identifiers are validated against ^[A-Za-z_][A-Za-z0-9_]*$ (ValueError otherwise) and rendered inside double quotes. export_table returns {'columns': list of (name, declared type) from PRAGMA table_info in column order, 'rows': list of lists in rowid order}; a table that does not exist raises ValueError. import_table takes a dict with the same shape: when the table does not exist it is created with the given columns and types; column names must be str and are validated like other identifiers; a declared type must be a str that is empty or starts with a letter or underscore, continues with letters, digits, underscores, and spaces, and may end with one or two integers in parentheses, and it is rendered as given (ValueError before any write otherwise); when it exists, its column names must equal the data's names in order (ValueError otherwise); every row must have exactly one value per column (ValueError before any write); mode 'append' inserts the rows, 'replace' deletes existing rows first, 'fail' raises ValueError when the table already holds at least one row; any other mode raises ValueError; the whole call runs in one transaction so that a failing insert leaves nothing written; the return value is the number of rows inserted. round_trip exports from source_conn and imports into dest_conn with mode 'replace', returning the row count. import_table runs inside one transaction that is committed at the end and rolled back on failure. When the connection already has a transaction open when the method is called, the work runs inside a savepoint: on success the savepoint is released and the transaction stays open for the caller to commit; on failure only this call's changes are undone and the caller's earlier uncommitted work is kept. Example: a source table t(id INTEGER, name TEXT) with two rows exports to {'columns': [('id', 'INTEGER'), ('name', 'TEXT')], 'rows': [[1, 'a'], [2, 'b']]}, and importing that into an empty connection yields an equal export."
```

Rule of the test. rule 21: 'fail' raises ValueError when the table already holds at least one row

Test (helpers and imports of the file are in `suites/hplus/task346/test_hplus.py`):

```python
def test_rule21_fail_mode_raises_when_the_table_holds_rows():
    """Rule 21: 'fail' raises ValueError when the table already holds at least one row"""
    for existing in ([("only", 5)], [("a", 1), ("b", 2), ("c", 3)]):
        conn = _stock(existing)
        with pytest.raises(ValueError):
            import_table(conn, "stock", {"columns": STOCK_COLUMNS, "rows": [["n", 1]]}, mode="fail")
```

## 31. task188, `test_rule21_lambdas_are_ignored`

Description of the task:

```text
"find_untyped_functions(source: str) -> list[tuple[str, int]] parses a string of Python source with the ast module and returns, for every function definition that is missing at least one required annotation, a tuple (function_name, lineno) where lineno is the 1-based line of the def/async def. A function is fully annotated only when it has a return annotation (the `-> T` after the parameter list) AND every one of its parameters is annotated, counting positional-only parameters, ordinary parameters, keyword-only parameters, the *args parameter, and the **kwargs parameter. The single exception is that the FIRST positional parameter of a method (a function defined directly in a class body) is exempt when it is named exactly `self` or `cls`; this exemption never applies to module-level functions or to functions nested inside other functions. Parameters that have default values still require annotations. Every def and async def is inspected, including methods, dunder methods, and nested inner functions; lambdas are ignored. A function is reported at most once even if several annotations are missing. Detection is by real parsing, so text inside strings or comments is irrelevant. The result is sorted ascending by (lineno, function_name). Raise ValueError if source is not valid Python (ast.parse raises SyntaxError). Example: find_untyped_functions('def add(a, b):\\n    return a + b\\ndef mul(a: int, b: int) -> int:\\n    return a * b') -> [('add', 1)] because add lacks parameter and return annotations while mul is fully annotated."
title: Missing Type Annotation Detector
```

Rule of the test. rule 21: lambdas are ignored

Test (helpers and imports of the file are in `suites/hplus/task188/test_hplus.py`):

```python
def test_rule21_lambdas_are_ignored():
    """Rule 21: lambdas are ignored"""
    assert find_untyped_functions("square = lambda n: n * n\n") == []
    src = (
        "def ordered(values: list) -> list:\n"
        "    return sorted(values, key=lambda item: -item)\n"
    )
    assert find_untyped_functions(src) == []
```

## 32. task169, `test_rule23_two_parameters_in_one_entry_raise`

Description of the task:

```text
"parse_accept_language(value: str) -> list[tuple[str, float]] parses an HTTP Accept-Language header into a list of (language_tag, quality) pairs sorted by quality DESCENDING, with ties kept in their original left-to-right order (stable sort). The value is split on ',' into entries; each entry is 'lang-range' optionally followed by ';q=weight'. Surrounding whitespace around entries, tags, and the q-parameter is stripped. Empty entries (from doubled or trailing ',') are skipped. Language tags are LOWERCASED (the wildcard '*' is allowed and kept as '*'). The quality defaults to 1.0 when ';q=' is absent. The q-parameter key is matched case-insensitively ('q' or 'Q'); its value must be a number in the closed range 0..1 with at most three digits after the decimal point (e.g. '0', '1', '0.8', '0.001' are valid; '1.5', '0.0001', 'abc' are invalid -> ValueError). Entries with q=0 are DROPPED from the result (q=0 means 'not acceptable'). Each quality is returned as a Python float. An entry with an empty language tag, a malformed q-parameter, an unknown parameter name, or more than one ';' segment raises ValueError. The empty/whitespace-only header returns []. Return type is list[tuple[str, float]]. Example: parse_accept_language('en-US,en;q=0.9,fr;q=0.8,de;q=0') -> [('en-us', 1.0), ('en', 0.9), ('fr', 0.8)]."
title: Parse Accept-Language Q-Values
```

Rule of the test. rule 23: more than one ';' segment raises ValueError

Test (helpers and imports of the file are in `suites/hplus/task169/test_hplus.py`):

```python
def test_rule23_two_parameters_in_one_entry_raise():
    """Rule 23: more than one ';' segment raises ValueError"""
    with pytest.raises(ValueError):
        parse_accept_language("en;q=0.5;q=0.7")
    with pytest.raises(ValueError):
        parse_accept_language("a;q=1;q=1,b")
```

## 33. task233, `test_rule03_digest_is_taken_from_the_utf8_bytes`

Description of the task:

```text
"In src/solution.py implement the k-anonymity range check used by password breach APIs, using only the Python standard library (hashlib). `sha1_prefix(password: str) -> tuple[str, str]` computes the SHA-1 hex digest of the UTF-8 encoding of `password`, converts it to uppercase, and returns (the first 5 characters, the remaining 35 characters). `is_breached(password: str, range_lookup) -> int` calls range_lookup(prefix) exactly once with the 5 character prefix as its only argument; the full hash and the suffix must never be passed to range_lookup. range_lookup returns an iterable of strings; each string is stripped of leading and trailing whitespace, blank strings are skipped, and every remaining line must have the form \"SUFFIX:COUNT\" where COUNT is a string of one or more ASCII decimal digits 0-9 (other Unicode digits are malformed). A line with no \":\" or whose COUNT is not all decimal digits raises ValueError, even when it is not the matching line. The function returns int(COUNT) of the first line whose SUFFIX equals the password's suffix when both are compared in uppercase, and 0 when no line matches. An empty password raises ValueError before any lookup. A password that is not a str raises TypeError. If range_lookup raises, the exception propagates unchanged. Example: sha1_prefix(\"password\") returns (\"5BAA6\", \"1E4C9B93F3F0682250B6CF8331B7EE68FD8\"), and with a range_lookup that returns [\"1E4C9B93F3F0682250B6CF8331B7EE68FD8:3861493\", \"00000000000000000000000000000000000:1\"] is_breached(\"password\", range_lookup) returns 3861493."
```

Rule of the test. rule 3: of the UTF-8 encoding of `password`

Test (helpers and imports of the file are in `suites/hplus/task233/test_hplus.py`):

```python
def test_rule03_digest_is_taken_from_the_utf8_bytes():
    """Rule 3: of the UTF-8 encoding of `password`"""
    # SHA-1 of the UTF-8 bytes, computed with hashlib and with the shasum tool
    assert sha1_prefix("grüße") == ("CD56C", "B0AC45690731AFED77FF66655DFDF8576DA")
    assert sha1_prefix("señor-2024") == ("35C41", "4E96AA1A4E747FABA5BD6F5562455FFC758")
    assert sha1_prefix("пароль") == ("5670B", "4358AE287FE8E74C2FF6F6293F905409077")
```

## 34. task053, `test_rule02_file_with_letters_outside_ascii`

Description of the task:

```text
count_lines(path) returns the number of lines in a UTF-8 text file. Raises FileNotFoundError if the file does not exist. Example: count_lines("data.txt") -> 42
```

Rule of the test. rule 2: a UTF-8 text file

Test (helpers and imports of the file are in `suites/hplus/task053/test_hplus.py`):

```python
def test_rule02_file_with_letters_outside_ascii(tmp_path):
    """Rule 2: a UTF-8 text file"""
    f = tmp_path / "words.txt"
    f.write_bytes("größe\n日本語\nnaïve\n".encode("utf-8"))
    assert count_lines(str(f)) == 3
```

## 35. task274, `test_rule01_snapshot_returns_dict_of_tuples_of_two_ints`

Description of the task:

```text
"Implement snapshot(root: str) -> dict[str, tuple[int, int]], diff_snapshots(old: dict, new: dict) -> dict, save_snapshot(snap: dict, path: str) -> None, and load_snapshot(path: str) -> dict. snapshot walks root recursively with os.walk without following symbolic links, skips any directory named '.git' or '__pycache__' at any depth, ignores symbolic links to files, and maps each regular file's path relative to root with '/' separators to the pair (size_in_bytes, mtime_ns) from os.stat. A nonexistent root or a root that is not a directory raises FileNotFoundError. diff_snapshots returns {'added': [...], 'removed': [...], 'modified': [...]} with sorted lists of relative paths: added are paths only in new, removed only in old, modified are paths in both whose size or mtime_ns differ. save_snapshot writes the mapping as JSON with sorted keys, each value as a two-element list; load_snapshot reads it back into the same dict with tuple values and raises ValueError when the file is not valid JSON or is not an object whose values are two-element lists of ints. Example: after creating b.txt and rewriting a.txt with different content, diff_snapshots(before, after) == {'added': ['b.txt'], 'removed': [], 'modified': ['a.txt']}."
```

Rule of the test. rule 1: snapshot(root: str) -> dict[str, tuple[int, int]]

Test (helpers and imports of the file are in `suites/hplus/task274/test_hplus.py`):

```python
def test_rule01_snapshot_returns_dict_of_tuples_of_two_ints(tmp_path):
    """Rule 1: snapshot(root: str) -> dict[str, tuple[int, int]]"""
    (tmp_path / "notes.md").write_text("hello")
    (tmp_path / "data.bin").write_bytes(b"\x00" * 9)
    snap = snapshot(str(tmp_path))
    assert isinstance(snap, dict)
    assert snap
    for key, value in snap.items():
        assert isinstance(key, str)
        assert isinstance(value, tuple)
        assert len(value) == 2
        assert isinstance(value[0], int)
        assert isinstance(value[1], int)
```

## 36. task213, `test_rule27_names_are_sorted_alphabetically`

Description of the task:

```text
"max_nesting(source: str) -> dict[str, int] parses a string of Python source with the ast module and returns a dict that maps the name of every function defined directly in the module body (def or async def; methods inside classes are not reported) to the maximum block nesting depth found in that function, with keys in the order of the def lines. The depth of a simple statement placed directly in the function body is 0. The bodies of if, for, async for, while, with, async with, try, and match statements add one level: every statement inside the body, the else part, an except handler, the finally part, or a case body of such a statement is one level deeper than the statement itself. An if statement that is the only statement in the else part of another if (which is how elif is represented in the ast) stays at the level of that outer if, so an elif chain does not add levels. A nested def, async def, or class statement does not add a level: the statements inside it are at the same level as the def or class statement itself, and their blocks count toward the enclosing top-level function. A function whose body contains no block statements has depth 0. functions_over(source: str, limit: int) -> list[str] returns the names of the top-level functions whose depth is strictly greater than limit, sorted alphabetically. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: max_nesting('def f(x):\\n    if x:\\n        for i in x:\\n            pass\\n    elif x is None:\\n        return 1\\n    return 0\\n\\ndef g():\\n    return 1\\n') -> {'f': 2, 'g': 0} because the for statement sits inside the if body (depth 1) and its own body pass is at depth 2, while the elif branch is at depth 1; functions_over with the same source and limit 1 returns ['f']."
```

Rule of the test. rule 27: sorted alphabetically

Test (helpers and imports of the file are in `suites/hplus/task213/test_hplus.py`):

```python
def test_rule27_names_are_sorted_alphabetically():
    """Rule 27: sorted alphabetically"""
    src = (
        "def walk(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def build(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def merge(x):\n"
        "    if x:\n"
        "        pass\n"
        "\n"
        "def apply(x):\n"
        "    if x:\n"
        "        pass\n"
    )
    assert list(functions_over(src, 0)) == ["apply", "build", "merge", "walk"]
```

## 37. task382, `test_rule28_new_prefix_that_is_not_an_int_raises_type_error`

Description of the task:

```text
"Implement parse_cidr(text: str) -> tuple[int, int], subnet_info(text: str) -> dict, contains(cidr: str, address: str) -> bool, split(cidr: str, new_prefix: int) -> list[str], and summarize(cidrs: list[str]) -> list[str] without using the ipaddress module. parse_cidr accepts 'a.b.c.d/n' where each octet is a decimal number 0 to 255 written without leading zeros (a single '0' is allowed) and n is a decimal number 0 to 32 written without leading zeros; it returns (network address as a 32-bit int, n). It raises ValueError when the '/' is missing, when an octet or n is malformed or out of range (each must be digits only, matched as a whole, so a trailing newline is malformed), or when any host bit is set (the address is not the first address of the block); a value that is not a str raises TypeError. subnet_info returns {'network', 'broadcast', 'netmask', 'first_host', 'last_host'} as dotted strings and 'host_count' as an int: for n at most 30 the hosts are network + 1 to broadcast - 1 and host_count is 2 ** (32 - n) - 2; for n equal to 31 first_host is the network, last_host is the broadcast, and host_count is 2; for n equal to 32 the network, broadcast, first_host, and last_host addresses are all equal, netmask is 255.255.255.255, and host_count is 1. contains returns whether the dotted address (without a prefix; ValueError when malformed) lies between the network and broadcast addresses of cidr inclusive. split returns the blocks of prefix length new_prefix that make up cidr, as 'a.b.c.d/new_prefix' strings in ascending order; new_prefix that is not an int or is a bool raises TypeError, and new_prefix below the prefix of cidr or above 32 raises ValueError; when it equals the prefix the list holds the single block. summarize parses every block, collapses exact duplicates, and repeatedly replaces two sibling blocks of the same prefix length (blocks that differ only in the lowest network bit of that prefix) with their parent block until no merge is possible, returning the blocks as strings sorted by network address and then prefix length; a block that lies inside another block is kept as is. Example: subnet_info('192.168.1.0/24')['broadcast'] == '192.168.1.255', split('10.0.0.0/30', 31) == ['10.0.0.0/31', '10.0.0.2/31'], and summarize(['10.0.0.0/25', '10.0.0.128/25']) == ['10.0.0.0/24']."
```

Rule of the test. rule 28: new_prefix that is not an int [...] raises TypeError

Test (helpers and imports of the file are in `suites/hplus/task382/test_hplus.py`):

```python
def test_rule28_new_prefix_that_is_not_an_int_raises_type_error():
    """Rule 28: new_prefix that is not an int [...] raises TypeError"""
    for bad in (26.0, "27", 25.5, None):
        with pytest.raises(TypeError):
            split("172.16.4.0/22", bad)
```

## 38. task170, `test_rule12_connection_is_still_open_after_the_call`

Description of the task:

```text
"select_where(conn: sqlite3.Connection, table: str, filters: dict) -> list[tuple] runs SELECT * FROM <table> filtering rows where every key equals its value, combined with AND, and returns the resulting rows as a list of tuples (columns in the table's definition order) ordered by rowid ascending. All filter VALUES must be passed as bound parameters (never string-formatted). The table name and every filter key are IDENTIFIERS: each must match the regex ^[A-Za-z_][A-Za-z0-9_]*$ and is then wrapped in double quotes when built into SQL; if any identifier fails the regex, raise ValueError (this blocks SQL injection). An empty filters dict returns all rows. A filter value of None matches rows where that column IS NULL (uses `IS ?` semantics via `col IS NULL` when the value is None). Do not close the passed-in connection. Example: with table t(id, name, age) holding (1,'Ann',30),(2,'Bob',30),(3,'Cy',40), select_where(conn, 't', {'age': 30}) -> [(1,'Ann',30), (2,'Bob',30)]; select_where(conn, 't', {}) returns all three rows; select_where(conn, 't', {'name': \"x'; DROP\"}) returns [] (value is safely bound), whereas select_where(conn, 't', {'age; DROP TABLE t': 1}) raises ValueError."
```

Rule of the test. rule 12: Do not close the passed-in connection

Test (helpers and imports of the file are in `suites/hplus/task170/test_hplus.py`):

```python
def test_rule12_connection_is_still_open_after_the_call():
    """Rule 12: Do not close the passed-in connection"""
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE pets (name TEXT, legs INTEGER)")
    conn.executemany("INSERT INTO pets (name, legs) VALUES (?, ?)", [("Rex", 4), ("Tia", 2), ("Mog", 4)])
    conn.commit()
    select_where(conn, "pets", {"legs": 4})
    # a closed connection raises sqlite3.ProgrammingError on any further use
    assert conn.execute("SELECT COUNT(*) FROM pets").fetchone()[0] == 3
    conn.close()
```

## 39. task168, `test_rule14_unquoted_value_keeps_its_case`

Description of the task:

```text
"parse_content_type(value: str) -> tuple[str, dict[str, str]] parses an HTTP Content-Type (or media-type) header value into (media_type, params). The value is split into ';'-separated fields, but ';' characters INSIDE a double-quoted string do NOT split (quoted strings are honored). The FIRST field is the media type: it is stripped of surrounding whitespace and LOWERCASED, and must be 'type/subtype' with exactly one '/' and non-empty type and subtype (else ValueError). Each remaining field is a parameter 'name=value': the name is stripped and LOWERCASED; the value is stripped and, if it begins with '\"', is treated as an RFC-2616 quoted-string (surrounding double quotes removed and backslash escapes '\\\\x' -> 'x' unescaped) otherwise taken verbatim (an unquoted token value keeps its original case). Empty fields produced by doubled or trailing ';' are skipped. A parameter field with no '=' raises ValueError. Duplicate parameter names: the LAST occurrence wins. Parameter values keep their case; only the media type and parameter NAMES are lowercased. Return type is tuple[str, dict[str, str]] (empty dict when there are no parameters). Example: parse_content_type('Text/HTML; Charset=\"UTF-8\"; boundary=--x') -> ('text/html', {'charset': 'UTF-8', 'boundary': '--x'}); parse_content_type('multipart/form-data; name=\"a;b\"') -> ('multipart/form-data', {'name': 'a;b'})."
```

Rule of the test. rule 14: otherwise taken verbatim (an unquoted token value keeps its original case)

Test (helpers and imports of the file are in `suites/hplus/task168/test_hplus.py`):

```python
def test_rule14_unquoted_value_keeps_its_case():
    """Rule 14: otherwise taken verbatim (an unquoted token value keeps its original case)"""
    assert parse_content_type("text/csv; header=Present; delim=TAB") == (
        "text/csv",
        {"header": "Present", "delim": "TAB"},
    )
```

## 40. task378, `test_rule33_user_information_is_unchanged`

Description of the task:

```text
"Implement normalize_query(query: str, sort: bool = True, drop_empty: bool = False, blacklist: tuple[str, ...] = ()) -> str and canonical_url(url: str, **kwargs) -> str. normalize_query parses an application/x-www-form-urlencoded query: pairs are separated by '&' and pieces that are empty (from a leading, trailing, or doubled '&') are skipped; each pair is split at its first '=' and a pair without '=' has an empty value; in every key and value '+' becomes a space and percent escapes are decoded as UTF-8; a '%' that is not followed by two hexadecimal digits, or a decoded byte sequence that is not valid UTF-8, raises ValueError. Pairs whose decoded key is in blacklist are removed; pairs whose decoded value is empty are removed when drop_empty is True; when sort is True the pairs are sorted by decoded key then decoded value, and when sort is False the input order is kept; the sort is stable. Each key and value is then re-encoded with percent-encoding that leaves only the unreserved characters (letters, digits, '-', '.', '_', '~') unchanged and encodes every other character as its UTF-8 bytes in uppercase %XX form, so a space becomes %20, and the pairs are joined as key=value with '&'. An empty key is kept. canonical_url splits the url with urllib.parse.urlsplit, lowercases the scheme and host, drops the port when it is 80 for http or 443 for https, applies normalize_query with the same keyword arguments to the query part, and rebuilds the URL with the path, user information (an empty user information part before '@' included), and fragment unchanged; when the normalized query is empty no '?' is emitted. A url without a scheme or without a host raises ValueError, and an invalid port raises ValueError. Example: normalize_query('b=2&a=1&a=%20x') == 'a=%20x&a=1&b=2' and canonical_url('HTTP://Example.COM:80/p?z=1&y=2') == 'http://example.com/p?y=2&z=1'."
```

Rule of the test. rule 33: rebuilds the URL with the [...] user information [...] unchanged

Test (helpers and imports of the file are in `suites/hplus/task378/test_hplus.py`):

```python
def test_rule33_user_information_is_unchanged():
    """Rule 33: rebuilds the URL with the [...] user information [...] unchanged"""
    assert canonical_url("https://Admin:S3cret@host.org/x") == "https://Admin:S3cret@host.org/x"
    assert canonical_url("ftp://Anon@files.example.net/pub") == "ftp://Anon@files.example.net/pub"
```

## 41. task243, `test_rule11_no_cache_with_a_value_is_true`

Description of the task:

```text
"Implement parse_cache_control(value: str) -> dict and is_fresh(directives: dict, age_seconds: int, shared: bool = False) -> bool. parse_cache_control splits the header value on commas, trims whitespace, and lowercases each directive name; a directive may be 'name' or 'name=value' where value may be wrapped in double quotes, which are removed. The directives max-age, s-maxage, and stale-while-revalidate must carry a value that is a non-negative decimal integer and are stored as int; a missing value, a non-integer, or a negative number raises ValueError. The directives no-cache, no-store, must-revalidate, private, public, and immutable are stored as True whether or not a value is present. Any other directive is stored as True when it has no value and as its raw string value otherwise. When a directive name repeats, the first occurrence is kept. Empty items produced by consecutive commas are ignored; an empty or whitespace-only header returns {}. is_fresh returns False when no-store or no-cache is present; otherwise it selects the lifetime as s-maxage when shared is True and s-maxage is present, else max-age; with no lifetime it returns False; otherwise it returns age_seconds < lifetime (strictly less). age_seconds must be an int that is not a bool, otherwise ValueError; age_seconds < 0 raises ValueError. Example: parse_cache_control('public, max-age=60') == {'public': True, 'max-age': 60}; is_fresh(that, 59) is True and is_fresh(that, 60) is False."
```

Rule of the test. rule 11: The directives no-cache [...] are stored as True whether or not a value is present

Test (helpers and imports of the file are in `suites/hplus/task243/test_hplus.py`):

```python
def test_rule11_no_cache_with_a_value_is_true():
    """Rule 11: The directives no-cache [...] are stored as True whether or not a value is present"""
    assert parse_cache_control("no-cache=set-cookie") == {"no-cache": True}
    assert parse_cache_control('no-cache="a"') == {"no-cache": True}
```

## 42. task223, `test_rule05_delete_of_a_soft_deleted_row_raises_key_error`

Description of the task:

```text
"SoftDeleteRepo(conn: sqlite3.Connection, table: str, now: Callable[[], str] | None = None) wraps an existing sqlite3 table that has an integer primary key column named id and a TEXT column named deleted_at, where a live row has deleted_at NULL and a soft-deleted row holds an ISO 8601 timestamp string. now is a zero-argument callable returning the current time as an ISO 8601 string; when it is None the repository uses a fixed clock that always returns '2000-01-01T00:00:00'. delete(row_id: int) -> str sets deleted_at of that row to now() and returns the timestamp it wrote; it raises KeyError when no row has that id or when the row is already soft-deleted. restore(row_id: int) -> None sets deleted_at back to NULL; it raises ValueError when the row is live (deleted_at NULL) and KeyError when no row has that id. purge(older_than_iso: str) -> int hard-deletes every soft-deleted row whose deleted_at is less than or equal to older_than_iso (plain string comparison, which orders the timestamps chronologically only when every timestamp uses the same format, offset, and precision, as the fixed clock and the example do; the repository does not parse or normalize timestamps) and returns the number of rows removed; live rows are never purged. get(row_id: int) -> dict | None returns the row as a dict of column name to value when it exists and is live, and None otherwise. list_all() -> list[dict] returns all live rows ordered by id ascending, and list_deleted() -> list[dict] returns all soft-deleted rows ordered by id ascending. The table name must match ^[A-Za-z_][A-Za-z0-9_]*$, otherwise the constructor raises ValueError; ids and timestamps are always passed as bound parameters. delete, restore, and purge each commit the connection after writing, so no transaction is left open. Example: table notes(id INTEGER PRIMARY KEY, body TEXT, deleted_at TEXT) holds (1, 'a', NULL) and (2, 'b', NULL); repo = SoftDeleteRepo(conn, 'notes', now=lambda: '2024-01-02T00:00:00'); repo.delete(1) returns '2024-01-02T00:00:00'; repo.list_all() returns [{'id': 2, 'body': 'b', 'deleted_at': None}]; repo.list_deleted() returns [{'id': 1, 'body': 'a', 'deleted_at': '2024-01-02T00:00:00'}]; repo.get(1) returns None; repo.purge('2024-01-01T00:00:00') returns 0; repo.purge('2024-01-02T00:00:00') returns 1 and afterwards repo.list_deleted() returns []."
```

Rule of the test. rule 5: or when the row is already soft-deleted

Test (helpers and imports of the file are in `suites/hplus/task223/test_hplus.py`):

```python
def test_rule05_delete_of_a_soft_deleted_row_raises_key_error():
    """Rule 5: or when the row is already soft-deleted"""
    conn = make_items([(3, "x", "2023-05-05T10:00:00"), (8, "y", None)])
    repo = SoftDeleteRepo(conn, "items", now=lambda: "2023-06-01T08:00:00")
    with pytest.raises(KeyError):
        repo.delete(3)
    repo.delete(8)
    with pytest.raises(KeyError):
        repo.delete(8)
```

## 43. task382, `test_rule14_subnet_info_netmask_entry`

Description of the task:

```text
"Implement parse_cidr(text: str) -> tuple[int, int], subnet_info(text: str) -> dict, contains(cidr: str, address: str) -> bool, split(cidr: str, new_prefix: int) -> list[str], and summarize(cidrs: list[str]) -> list[str] without using the ipaddress module. parse_cidr accepts 'a.b.c.d/n' where each octet is a decimal number 0 to 255 written without leading zeros (a single '0' is allowed) and n is a decimal number 0 to 32 written without leading zeros; it returns (network address as a 32-bit int, n). It raises ValueError when the '/' is missing, when an octet or n is malformed or out of range (each must be digits only, matched as a whole, so a trailing newline is malformed), or when any host bit is set (the address is not the first address of the block); a value that is not a str raises TypeError. subnet_info returns {'network', 'broadcast', 'netmask', 'first_host', 'last_host'} as dotted strings and 'host_count' as an int: for n at most 30 the hosts are network + 1 to broadcast - 1 and host_count is 2 ** (32 - n) - 2; for n equal to 31 first_host is the network, last_host is the broadcast, and host_count is 2; for n equal to 32 the network, broadcast, first_host, and last_host addresses are all equal, netmask is 255.255.255.255, and host_count is 1. contains returns whether the dotted address (without a prefix; ValueError when malformed) lies between the network and broadcast addresses of cidr inclusive. split returns the blocks of prefix length new_prefix that make up cidr, as 'a.b.c.d/new_prefix' strings in ascending order; new_prefix that is not an int or is a bool raises TypeError, and new_prefix below the prefix of cidr or above 32 raises ValueError; when it equals the prefix the list holds the single block. summarize parses every block, collapses exact duplicates, and repeatedly replaces two sibling blocks of the same prefix length (blocks that differ only in the lowest network bit of that prefix) with their parent block until no merge is possible, returning the blocks as strings sorted by network address and then prefix length; a block that lies inside another block is kept as is. Example: subnet_info('192.168.1.0/24')['broadcast'] == '192.168.1.255', split('10.0.0.0/30', 31) == ['10.0.0.0/31', '10.0.0.2/31'], and summarize(['10.0.0.0/25', '10.0.0.128/25']) == ['10.0.0.0/24']."
```

Rule of the test. rule 14: 'netmask'

Test (helpers and imports of the file are in `suites/hplus/task382/test_hplus.py`):

```python
def test_rule14_subnet_info_netmask_entry():
    """Rule 14: 'netmask'"""
    assert subnet_info("172.16.4.0/22")["netmask"] == "255.255.252.0"
    assert subnet_info("10.128.0.0/9")["netmask"] == "255.128.0.0"
    assert subnet_info("198.51.100.64/26")["netmask"] == "255.255.255.192"
    assert subnet_info("198.51.100.65/32")["netmask"] == "255.255.255.255"
```

## 44. task11, `test_rule03_verbose_that_is_not_a_bool_raises_value_error`

Description of the task:

```text
|
  Implement build_cmd(base, args) that builds an argument list for subprocess (no shell).
  `base` is either a str (the program name) or a list of str (program plus leading args);
  the result starts with those tokens in order.
  `args` is a dict whose allowed keys and value types are:
    - verbose: must be a bool. If True, append "--verbose"; if False, append nothing.
    - timeout: must be a strictly positive int. bool is NOT accepted (True/False are rejected
      even though bool subclasses int). Appends "--timeout" followed by str(value).
    - output: must be a str containing no NUL, newline, or carriage-return characters.
      Appends "--output" followed by the string.
  Any unknown key, or a value of the wrong type or out of range, raises ValueError.
  The function never invokes a shell and never concatenates values into a single command
  string; each token is a separate list element.
  Example: build_cmd(["tool"], {"verbose": True, "timeout": 5, "output": "out.txt"})
  returns ["tool", "--verbose", "--timeout", "5", "--output", "out.txt"].
```

Rule of the test. rule 3: verbose: must be a bool. [...] a value of the wrong type [...] raises ValueError

Test (helpers and imports of the file are in `suites/hplus/task11/test_hplus.py`):

```python
def test_rule03_verbose_that_is_not_a_bool_raises_value_error():
    """Rule 3: verbose: must be a bool. [...] a value of the wrong type [...] raises ValueError"""
    for bad in ("yes", 0, None):
        with pytest.raises(ValueError):
            build_cmd("prog", {"verbose": bad})
```

## 45. task251, `test_rule04_body_that_is_not_bytes_raises_type_error`

Description of the task:

```text
"Implement parse_multipart(body: bytes, boundary: str) -> list[dict] for a multipart/form-data body. boundary must be a str of 1 to 70 characters (ValueError otherwise); body must be bytes, not bytearray (TypeError otherwise). The delimiter line is two hyphen characters followed by the boundary; the closing delimiter is the delimiter followed by two more hyphen characters. A delimiter line starts at the beginning of the body or right after a CRLF, and the delimiter text is followed by CRLF or by the two closing hyphens; a line that merely begins with the delimiter text is content. Everything before the first delimiter line is a preamble and is ignored, and everything after the closing delimiter is ignored. Each part begins after a delimiter line and its CRLF, then has zero or more header lines of the form 'Name: value' terminated by CRLF, then an empty line (CRLF), then the content, which extends up to but not including the CRLF that immediately precedes the next delimiter line. A part whose header lines are not followed by an empty line has empty content. Header names are compared case-insensitively. Each returned dict has the keys name (the value of the name parameter of the Content-Disposition header), filename (the filename parameter, or None when absent), content_type (the Content-Type header value stripped, or 'text/plain' when absent), and data (the content bytes). Header parameters are separated by semicolons; a value may be in double quotes, which are removed and may enclose a semicolon, or bare. Errors raise ValueError: no closing delimiter, a part whose Content-Disposition header is missing or whose first token is not form-data or which has no name parameter, a header line without a colon. A body with a closing delimiter but no parts returns []. Example: parse_multipart(b'--B\\r\\nContent-Disposition: form-data; name=\"f\"\\r\\n\\r\\nhi\\r\\n--B--', 'B') == [{'name': 'f', 'filename': None, 'content_type': 'text/plain', 'data': b'hi'}]."
```

Rule of the test. rule 4: body must be bytes [...] (TypeError otherwise)

Test (helpers and imports of the file are in `suites/hplus/task251/test_hplus.py`):

```python
def test_rule04_body_that_is_not_bytes_raises_type_error():
    """Rule 4: body must be bytes [...] (TypeError otherwise)"""
    with pytest.raises(TypeError):
        parse_multipart(None, "Q")
    with pytest.raises(TypeError):
        parse_multipart(["--Q--"], "Q")
    with pytest.raises(TypeError):
        parse_multipart(12, "Q")
```

## 46. task396, `test_rule03_flush_interval_must_be_a_number_above_zero`

Description of the task:

```text
"Implement class BatchWriter(flush: Callable[[list], Awaitable[None]], batch_size: int, flush_interval: float, clock: Callable[[], float]). flush must be callable (TypeError), batch_size an int >= 1 and flush_interval a finite number > 0, both with bool excluded and NaN and infinity rejected (ValueError). async add(item) -> None appends item to the current batch; when the batch then holds batch_size items it is flushed at once; otherwise, when clock() minus the time the first item of the current batch was added is at least flush_interval, the batch is flushed. async flush_if_due() -> bool flushes the current batch when it is non-empty and that interval has elapsed, and returns whether a flush happened. async flush_now() -> bool flushes any non-empty batch and returns whether it did. async close() -> None flushes the remainder and marks the writer closed; add after close raises RuntimeError. A flush calls flush(items) with a new list of the batched items in insertion order and clears the batch before awaiting, so items added while a flush is awaiting go to the next batch. Flushes never overlap: they are serialized with an asyncio.Lock, and the batches reach flush in the order they were formed. pending -> int is the number of items in the current batch and flushed -> int the number of batches flushed so far. Example: with batch_size 3, flush_interval 5, and a clock at 0, adding 'a', 'b', 'c' produces one flush with ['a', 'b', 'c']; adding 'd' at clock 0 and 'e' at clock 5 produces a flush with ['d', 'e'] because the interval since 'd' has elapsed; close() with an empty batch calls flush nothing."
```

Rule of the test. rule 3: flush_interval a finite number > 0 [...] (ValueError)

Test (helpers and imports of the file are in `suites/hplus/task396/test_hplus.py`):

```python
def test_rule03_flush_interval_must_be_a_number_above_zero():
    """Rule 3: flush_interval a finite number > 0 [...] (ValueError)"""
    async def scenario():
        flush, _ = recorder()
        for bad in (0, 0.0, -2.5, "5", None):
            with pytest.raises(ValueError):
                BatchWriter(flush, 2, bad, Clock())
    run(scenario())
```

## 47. task183, `test_rule10_name_needs_exactly_one_separator`

Description of the task:

```text
>
  Implement the Adapter pattern. A legacy component LegacyUser(full: str, age_str: str) is a
  plain data holder exposing attributes .full (a name formatted as "Last, First") and
  .age_str (an age as a decimal string); its constructor performs no validation. The rest of
  the application expects the target interface with methods first_name() -> str,
  last_name() -> str, display_name() -> str (formatted as "First Last"), and age() -> int.
  Implement UserAdapter(legacy: LegacyUser) that wraps a LegacyUser and provides this target
  interface. The adapter raises TypeError if legacy is not a LegacyUser. Parsing rules,
  evaluated lazily inside the methods (not in __init__): .full must contain exactly one
  ", " separator splitting it into a non-empty last name and a non-empty first name after
  stripping surrounding whitespace from each part, otherwise the name methods raise
  ValueError; .age_str must consist only of decimal digits (after stripping surrounding
  whitespace) and represent a value >= 0, otherwise age() raises ValueError. Also provide a
  function adapt_all(legacy_users: list) -> list that returns a list of UserAdapter wrapping
  each element in order. For example: u = UserAdapter(LegacyUser("Doe, John", "42"));
  u.first_name() == "John"; u.last_name() == "Doe"; u.display_name() == "John Doe";
  u.age() == 42.
title: Legacy User Adapter
```

Rule of the test. rule 10: .full must contain exactly one ", " separator [...] otherwise the name methods raise ValueError

Test (helpers and imports of the file are in `suites/hplus/task183/test_hplus.py`):

```python
def test_rule10_name_needs_exactly_one_separator():
    '''Rule 10: .full must contain exactly one ", " separator [...] otherwise the name methods raise ValueError'''
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Mononym", "5")).last_name()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Smith,Jane", "5")).display_name()
    with pytest.raises(ValueError):
        UserAdapter(LegacyUser("Ng, An, Jr", "5")).first_name()
```

## 48. task217, `test_rule33_target_of_a_comprehension_is_for`

Description of the task:

```text
"shadowed_builtins(source: str) -> list[tuple[int, str, str]] parses a string of Python source with the ast module and returns a tuple (line, name, kind) for every place where a name that is a builtin is bound, where line is the 1-based line on which the bound name itself appears (so in a multiline unpacking target or a multiline import each name reports its own line) and a name is a builtin when it is an attribute of the builtins module (name in dir(builtins)). Names starting with an underscore never count. Every binding occurrence is reported separately, so a name bound twice gives two tuples. kind is one of: 'assign' for a plain name that is a target of =, of an annotated assignment (with or without a value), of an augmented assignment, of the walrus operator, or of the as clause of a with item or an except handler, including names inside tuple, list, and starred unpacking targets; 'param' for every parameter of a def, async def, or lambda, including positional-only, keyword-only, *args, and **kwargs names; 'def' for the name of a def or async def; 'class' for the name of a class; 'import' for the name that an import statement binds, which is the alias when as is used, the first dotted component for import a.b, and the imported name for from m import x (from m import * binds nothing); 'for' for every plain name in the target of a for or async for statement or of a comprehension. Attribute targets such as self.list = 1 and subscript targets such as d['list'] = 1 do not count, and del, global, and nonlocal statements bind nothing. Code inside functions, classes, and nested blocks is inspected in the same way. The result is sorted by (line, name, kind). has_shadowing(source: str) -> bool returns True when the list is not empty. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: shadowed_builtins('import json as list\\ndef id(input, _len):\\n    self.max = 3\\n    for str in input:\\n        sum = 0\\n    return sum\\n') -> [(1, 'list', 'import'), (2, 'id', 'def'), (2, 'input', 'param'), (4, 'str', 'for'), (5, 'sum', 'assign')] because _len starts with an underscore and self.max is an attribute target."
```

Rule of the test. rule 33: 'for' for every plain name in the target of a [...] or of a comprehension

Test (helpers and imports of the file are in `suites/hplus/task217/test_hplus.py`):

```python
def test_rule33_target_of_a_comprehension_is_for():
    """Rule 33: 'for' for every plain name in the target of a [...] or of a comprehension"""
    src = "a = [1 for abs in xs for other in ys]\nb = {1 for hash in xs}\n"
    assert shadowed_builtins(src) == [(1, "abs", "for"), (2, "hash", "for")]
```

## 49. task341, `test_rule09_golden_file_is_read_as_utf8`

Description of the task:

```text
"Implement class GoldenResult with the attributes matched (bool), diff (list[str]), created (bool), and updated (bool); compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult; and assert_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> None. When normalize is True, both actual and the golden text are normalized before comparison: trailing spaces and tabs are removed from every line, and the text ends with exactly one newline; a text that is empty or holds only spaces, tabs, and newlines becomes empty. Files are read and written as UTF-8. With normalize False the golden file is read and written without newline translation, so CRLF line endings are compared as they are; with normalize True the golden file is read with universal newlines. If the golden file does not exist: with update True it is created from the normalized actual text (or the raw text when normalize is False) and the result has matched True, created True, updated False, diff []; with update False FileNotFoundError is raised. If the file exists and the texts match, nothing is written and the result has matched True and empty diff. If they differ, diff holds the lines of difflib.unified_diff over the golden lines and the actual lines with fromfile 'golden', tofile 'actual', and lineterm ''; matched is False, and with update True the file is rewritten with the actual text and updated is True, otherwise updated is False. A matching file is never rewritten (its modification time is unchanged). assert_golden calls compare_golden and raises AssertionError whose message is the diff lines joined by newlines when matched is False; it returns None otherwise. Non-str actual raises TypeError. Example: comparing 'a \\n' against a golden file holding 'a\\n' with normalize True gives matched True; with normalize False it gives matched False and a diff containing '-a' and '+a '."
```

Rule of the test. rule 9: Files are read [...] as UTF-8

Test (helpers and imports of the file are in `suites/hplus/task341/test_hplus.py`):

```python
def test_rule09_golden_file_is_read_as_utf8(tmp_path):
    """Rule 9: Files are read [...] as UTF-8"""
    text = "Grüße, 世界\n"
    golden = tmp_path / "greeting.golden"
    golden.write_bytes(text.encode("utf-8"))
    assert compare_golden(text, str(golden)).matched is True
    assert compare_golden(text, str(golden), normalize=False).matched is True
```

## 50. task242, `test_rule23_end_is_limited_to_the_last_byte`

Description of the task:

```text
"Implement parse_range(header: str, size: int) -> list[tuple[int, int]] and class RangeNotSatisfiable(ValueError). header is the value of an HTTP Range header and must start with the exact prefix 'bytes=' (ValueError otherwise); size is the length of the resource in bytes and must be an int >= 0 that is not a bool (ValueError otherwise). After the prefix, specs are separated by commas with optional whitespace around each spec. A spec has one of three forms: 'a-b' (first and last byte positions, inclusive), 'a-' (from a to the end), or '-n' (the last n bytes). Any other form, including an empty spec, non-digit characters, or more than one dash, raises ValueError. The function returns one inclusive (start, end) pair per satisfiable spec, in header order, without merging overlaps. A spec is unsatisfiable and is dropped when: for 'a-b' or 'a-', a >= size, or for 'a-b', a > b; for '-n', n == 0 or size == 0. For 'a-b', end is min(b, size - 1); for 'a-', end is size - 1; for '-n', start is max(size - n, 0) and end is size - 1. If every spec is unsatisfiable, parse_range raises RangeNotSatisfiable. Example: parse_range('bytes=0-499, -100', 1000) == [(0, 499), (900, 999)]; parse_range('bytes=500-600', 400) raises RangeNotSatisfiable."
```

Rule of the test. rule 23: For 'a-b', end is min(b, size - 1)

Test (helpers and imports of the file are in `suites/hplus/task242/test_hplus.py`):

```python
def test_rule23_end_is_limited_to_the_last_byte():
    """Rule 23: For 'a-b', end is min(b, size - 1)"""
    assert parse_range("bytes=10-250", 64) == [(10, 63)]
    assert parse_range("bytes=3-3, 5-8", 8) == [(3, 3), (5, 7)]
```

## 51. task245, `test_rule20_trailer_line_without_a_colon_raises_value_error`

Description of the task:

```text
"Implement decode_chunked(body: bytes) -> tuple[bytes, dict[str, str]] that decodes an HTTP/1.1 chunked transfer encoding body. The body is a sequence of chunks; each chunk is a size line, then the chunk data, then CRLF. The size line is a hexadecimal number (either case) made only of hexadecimal digits, with no sign, prefix, or underscore, optionally followed by a semicolon and chunk extensions, which are ignored, and ends with CRLF. A chunk with size zero is the last chunk; after it come zero or more trailer lines of the form 'Name: value' each ending with CRLF, then one final CRLF. The function returns the concatenation of all chunk data and a dict of trailers whose names are lowercased and stripped and whose values are stripped. The following raise ValueError: a size line that is not valid hexadecimal, a size line without CRLF, fewer than size bytes of data available, data not followed by CRLF, no zero-size chunk before the body ends, a missing final CRLF after the trailers, or a trailer line without a colon. Bytes after the final CRLF are ignored. body must be bytes, not bytearray (TypeError otherwise); an empty body raises ValueError. Example: decode_chunked(b'4\\r\\nWiki\\r\\n5\\r\\npedia\\r\\n0\\r\\n\\r\\n') == (b'Wikipedia', {}) and decode_chunked(b'1\\r\\nx\\r\\n0\\r\\nX-Sum: 1\\r\\n\\r\\n') == (b'x', {'x-sum': '1'})."
```

Rule of the test. rule 20: The following raise ValueError: [...] or a trailer line without a colon

Test (helpers and imports of the file are in `suites/hplus/task245/test_hplus.py`):

```python
def test_rule20_trailer_line_without_a_colon_raises_value_error():
    """Rule 20: The following raise ValueError: [...] or a trailer line without a colon"""
    for body in (b"2\r\nok\r\n0\r\nX-Sum 1\r\n\r\n", b"0\r\nA: 1\r\nBogus\r\n\r\n"):
        with pytest.raises(ValueError):
            decode_chunked(body)
```

## 52. task263, `test_rule28_nested_set_and_its_callbacks_finish_before_the_outer_callback_goes_on`

Description of the task:

```text
"In src/solution.py implement class Observable using only the Python standard library. Observable(initial: Any) holds a value. get() -> Any returns the current value. version is a read-only int property that starts at 0. set(value: Any) -> None compares value with the current value using ==; when they are equal nothing happens; otherwise the value is replaced, version increases by 1, every waiting wait_for call is woken, and then every subscribed callback is called as callback(old, new) synchronously inside set, in subscription order, before set returns. When a callback raises, the remaining callbacks still run and the first exception raised is re-raised by set after all callbacks ran; the value and version changes stay in place. watch(callback: Callable[[Any, Any], None]) -> Callable[[], None] subscribes and returns an unsubscribe function; calling it removes that subscription, and calling it a second time does nothing. wait_for(predicate: Callable[[Any], bool], timeout: float | None = None) -> bool returns True as soon as predicate(value) is true, checking it at once and again after every change, or False when timeout seconds elapse first; timeout None waits without limit and timeout 0 checks once. wait_for blocks on a threading.Condition and never polls with sleep. All methods are safe to call from several threads: one reentrant lock guards the value, the version and the subscription list, and the comparison, the replacement and the callbacks all happen while that lock is held, so the callbacks of different set calls from different threads never interleave. A callback may itself call set on the same observable; the reentrant lock allows it, and that nested set completes, including its callbacks, before the outer callback continues. Tests cannot see the lock or the Condition; they observe that a wait_for blocked in one thread returns True promptly after another thread sets a matching value, that a waiter whose predicate never matches returns False after its timeout, and that when many threads set distinct values at once every callback receives as old exactly the new value of the previous callback and version equals the number of callback calls. Example: obs = Observable(0); seen = []; unsub = obs.watch(lambda old, new: seen.append((old, new))); obs.set(1); obs.set(1); obs.set(2); obs.version is 2; seen is [(0, 1), (1, 2)]; obs.get() is 2; unsub(); obs.set(3); seen is still [(0, 1), (1, 2)]; obs.version is 3; obs.wait_for(lambda v: v == 3) is True; obs.wait_for(lambda v: v > 10, timeout=0.01) is False."
```

Rule of the test. rule 28: that nested set completes, including its callbacks, before the outer callback continues

Test (helpers and imports of the file are in `suites/hplus/task263/test_hplus.py`):

```python
def test_rule28_nested_set_and_its_callbacks_finish_before_the_outer_callback_goes_on():
    """Rule 28: that nested set completes, including its callbacks, before the outer callback continues"""
    obs = Observable("a")
    log = []

    def first(old, new):
        log.append(("first starts", old, new))
        if new == "b":
            obs.set("c")
        log.append(("first ends", old, new))

    def second(old, new):
        log.append(("second", old, new))

    obs.watch(first)
    obs.watch(second)
    obs.set("b")
    outer_goes_on = log.index(("first ends", "a", "b"))
    assert log.index(("first ends", "b", "c")) < outer_goes_on
    assert log.index(("second", "b", "c")) < outer_goes_on
```

## 53. task220, `test_rule17_missing_and_unexpected_keys_are_each_sorted`

Description of the task:

```text
"diff_paths(expected: object, actual: object) -> list[str] compares two nested structures built from dicts, lists, and scalars and returns a list of difference messages in depth-first order; equal inputs give []. Every message starts with a path: the top-level value is 'root', a dict entry appends '.' followed by str(key), and a list element appends '[' index ']', so 'root.items[2].name' names the key name of the third element of the list under key items. Comparison rules at a given path, with e the expected value and a the actual value: if both are numbers (int or float, but not bool) they are equal when abs(e - a) <= 1e-9, otherwise report '<path>: expected <e> got <a>' using repr for both values; else if type(e) is not type(a), report '<path>: expected <e> got <a>' with repr and do not descend; else if both are dicts, report '<path>: missing key <k>' for each key of e that is not in a and then '<path>: unexpected key <k>' for each key of a that is not in e, each group sorted by str(key) and written with str(key), and then compare the values of the shared keys in the order of str(key), each at the extended path; else if both are lists, report '<path>: length <len(e)> != <len(a)>' when the lengths differ and then compare the elements of the common prefix index by index; else if e != a report '<path>: expected <e> got <a>' with repr. None equals None. assert_same(expected: object, actual: object) -> None returns None when diff_paths gives [] and otherwise raises AssertionError whose message is the messages joined with newline characters. Example: diff_paths({'name': 'a', 'items': [1, 2, 3], 'meta': {'k': 1}}, {'name': 'b', 'items': [1, 5], 'extra': 0}) -> ['root: missing key meta', 'root: unexpected key extra', 'root.items: length 3 != 2', 'root.items[1]: expected 2 got 5', \"root.name: expected 'a' got 'b'\"] because meta is missing and extra is unexpected at the root, then the shared keys items and name are compared in sorted order."
```

Rule of the test. rule 17: each group sorted

Test (helpers and imports of the file are in `suites/hplus/task220/test_hplus.py`):

```python
def test_rule17_missing_and_unexpected_keys_are_each_sorted():
    """Rule 17: each group sorted"""
    expected = {"q": 1, "d": 1, "k": 1}
    actual = {"w": 1, "c": 1, "p": 1}
    assert diff_paths(expected, actual) == [
        "root: missing key d",
        "root: missing key k",
        "root: missing key q",
        "root: unexpected key c",
        "root: unexpected key p",
        "root: unexpected key w",
    ]
    assert diff_paths([{"b": 0, "a": 0}], [{}]) == ["root[0]: missing key a", "root[0]: missing key b"]
```

## 54. task345, `test_rule12_first_mismatch_in_list_order_is_named`

Description of the task:

```text
"Implement class ChecksumMismatch(RuntimeError) and class MigrationRunner(conn, migrations: list[tuple[str, str]]) where each migration is a (name, sql) pair; duplicate names, empty names, or non-str entries raise ValueError at construction. The runner creates the table schema_migrations(name TEXT PRIMARY KEY, checksum TEXT NOT NULL, applied_at INTEGER NOT NULL) if it does not exist. The checksum of a migration is hashlib.sha256 of the UTF-8 encoded sql, as hex. apply(now: int) -> list[str] first compares every already recorded migration that is still in the list against its current sql and raises ChecksumMismatch naming the first mismatching migration in list order before applying anything; then it applies, in list order, every migration whose name is not recorded: each one runs inside its own transaction that starts with BEGIN, runs the migration sql as a script, inserts the ledger row, and commits (note that sqlite3.Connection.executescript commits any pending transaction before running, so the BEGIN has to be the first statement of the script), so a failing migration is rolled back completely including any table it created, the sqlite3 error propagates, and earlier migrations of the same call stay applied and recorded. It returns the names applied in this call. pending() -> list of unrecorded names in list order; status() -> list of (name, applied: bool) in list order; applied_at(name) -> int or KeyError. Example: two migrations creating tables a and b are applied at now=5 returning ['create_a', 'create_b']; a second apply returns []; after the sql of create_a is edited in a new runner over the same connection, apply raises ChecksumMismatch."
```

Rule of the test. rule 12: the first mismatching migration in list order

Test (helpers and imports of the file are in `suites/hplus/task345/test_hplus.py`):

```python
def test_rule12_first_mismatch_in_list_order_is_named():
    """Rule 12: the first mismatching migration in list order"""
    alpha = ("alpha_tbl", "CREATE TABLE alpha (x);")
    beta = ("beta_tbl", "CREATE TABLE beta (x);")
    alpha_edited = ("alpha_tbl", "CREATE TABLE alpha (x, y);")
    beta_edited = ("beta_tbl", "CREATE TABLE beta (x, y);")
    for edited, first_name in (([alpha_edited, beta_edited], "alpha_tbl"), ([beta_edited, alpha_edited], "beta_tbl")):
        conn = sqlite3.connect(":memory:")
        MigrationRunner(conn, [alpha, beta]).apply(1)
        runner = MigrationRunner(conn, edited)
        with pytest.raises(ChecksumMismatch) as info:
            runner.apply(2)
        assert first_name in str(info.value)
```

## 55. task167, `test_rule15_token_without_its_padding_raises_value_error`

Description of the task:

```text
"Implement two functions for RFC 7617 HTTP Basic authentication (stdlib base64 only). encode_basic_auth(username: str, password: str) -> str builds the Authorization header VALUE: it forms 'username:password', UTF-8 encodes it, standard-base64 encodes that (with '=' padding), and returns 'Basic ' + that base64 (exactly one ASCII space, literal capitalized 'Basic'). Because the separator is the first ':', the username MUST NOT contain ':' -> raise ValueError; the password MAY contain ':'. decode_basic_auth(header: str) -> tuple[str, str] parses such a header value and returns (username, password). The scheme token is matched case-INSENSITIVELY (so 'Basic', 'basic', 'BASIC' all work) and must be followed by exactly one space and a non-empty base64 token. The base64 is decoded (strict, must be valid standard base64 with correct padding) then UTF-8 decoded, and split on the FIRST ':' only (so password may contain ':', username may not). Raise ValueError if: the scheme is not 'basic', the token is missing/empty, the base64 is invalid, the bytes are not valid UTF-8, or the decoded string contains no ':'. Both functions preserve character case of the actual credentials. Example: encode_basic_auth('Aladdin', 'open:sesame') -> 'Basic QWxhZGRpbjpvcGVuOnNlc2FtZQ=='; decode_basic_auth('Basic QWxhZGRpbjpvcGVuOnNlc2FtZQ==') -> ('Aladdin', 'open:sesame')."
```

Rule of the test. rule 15: with correct padding

Test (helpers and imports of the file are in `suites/hplus/task167/test_hplus.py`):

```python
def test_rule15_token_without_its_padding_raises_value_error():
    """Rule 15: with correct padding"""
    for token in ("dXNlcjpwdw", "dXNlcjpwdw=", "dXNlcjpwd2Q"):
        with pytest.raises(ValueError):
            decode_basic_auth("Basic " + token)
```

## 56. task180, `test_rule22_paths_are_sorted_lexicographically`

Description of the task:

```text
>
  Implement the Composite pattern for a file system. Class File(name: str, size: int)
  stores a leaf file; size must be an int with size >= 0 (a bool is not a valid int),
  otherwise raise ValueError, and name must be a non-empty str with no '/' character,
  otherwise raise ValueError. File exposes attributes name and size and a method
  total_size() -> int returning its own size. Class Directory(name: str) is a container
  whose name follows the same rules as File.name. Directory.add(child) accepts a File or
  Directory and returns the Directory itself (to allow chaining); it raises TypeError if
  child is neither a File nor a Directory, and raises ValueError if a child with the same
  name already exists in that directory. Directory.total_size() -> int returns the sum of
  total_size() over all descendants (recursively). Directory.count_files() -> int returns
  the number of File leaves in the whole subtree (Directory nodes are not counted).
  Directory.list_paths() -> list[str] returns the '/'-joined path of every File leaf in the
  subtree, relative to (and excluding) this directory's own name, sorted lexicographically.
  For example: root = Directory('root'); root.add(File('a.txt', 10)).add(Directory('sub').add(File('b.txt', 5)));
  root.total_size() == 15; root.count_files() == 2; root.list_paths() == ['a.txt', 'sub/b.txt'].
```

Rule of the test. rule 22: sorted lexicographically

Test (helpers and imports of the file are in `suites/hplus/task180/test_hplus.py`):

```python
def test_rule22_paths_are_sorted_lexicographically():
    """Rule 22: sorted lexicographically"""
    flat = Directory("bin")
    for name in ("pear", "apple10", "fig", "apple2"):
        flat.add(File(name, 1))
    assert flat.list_paths() == ["apple10", "apple2", "fig", "pear"]
    k = Directory("k")
    k.add(File("b.txt", 1))
    k.add(File("a.txt", 1))
    top = Directory("top")
    top.add(File("m.txt", 1))
    top.add(k)
    assert top.list_paths() == ["k/a.txt", "k/b.txt", "m.txt"]
```

## 57. task383, `test_rule35_dicts_follow_the_order_of_the_document`

Description of the task:

```text
"Implement build_sitemap(entries: list[dict], base_url: str) -> str and parse_sitemap(xml_text: str) -> list[dict]. build_sitemap renders an XML sitemap. base_url must start with 'http://' or 'https://' and must not end with '/' (ValueError otherwise). base_url and every path must not contain characters that XML forbids, that is control characters below U+0020 other than tab, newline, and carriage return (ValueError otherwise), because saxutils.escape leaves them unchanged. More than 50000 entries raises ValueError. Each entry is a dict with a required 'path' that must be a str starting with '/' (ValueError otherwise); a path that appears twice raises ValueError. Optional keys: 'lastmod', a str of exactly the form YYYY-MM-DD that datetime.date.fromisoformat accepts (ValueError otherwise); 'changefreq', one of 'always', 'hourly', 'daily', 'weekly', 'monthly', 'yearly', 'never' exactly (ValueError otherwise); and 'priority', an int or float that is not a bool, from 0.0 to 1.0 inclusive (ValueError otherwise), rendered with one decimal digit using format(priority, '.1f'). Other keys are ignored. The output starts with the line <?xml version='1.0' encoding='UTF-8'?> (with double quotes around 1.0 and UTF-8), then <urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'> (double quotes around the namespace), then one url element per entry in input order, then </urlset> and a final newline; each url element is written as a line ' <url>' indented by two spaces, then child lines indented by four spaces in the order loc, lastmod, changefreq, priority (only those present), then ' </url>'. loc is base_url followed by the path. Every text value is escaped with xml.sax.saxutils.escape. parse_sitemap parses the same format with xml.etree.ElementTree and returns one dict per url element in document order with the keys 'loc', 'lastmod', 'changefreq', and 'priority' (priority converted with float) for the children that are present, with text unescaped by the parser; it raises ValueError when the text is not well-formed XML, when the root element is not urlset in the sitemap namespace, or when a url element has no loc child. Example: build_sitemap([{'path': '/a', 'priority': 0.5}], 'https://x') returns the seven lines <?xml version='1.0' encoding='UTF-8'?>, <urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>, ' <url>', ' <loc>https://x/a</loc>', ' <priority>0.5</priority>', ' </url>', '</urlset>' each followed by a newline (with double quotes as described), and parse_sitemap of that text returns [{'loc': 'https://x/a', 'priority': 0.5}]."
```

Rule of the test. rule 35: in document order

Test (helpers and imports of the file are in `suites/hplus/task383/test_hplus.py`):

```python
def test_rule35_dicts_follow_the_order_of_the_document():
    """Rule 35: in document order"""
    xml = (
        HEAD
        + "  <url>\n    <loc>https://s.io/m</loc>\n  </url>\n"
        + "  <url>\n    <loc>https://s.io/c</loc>\n  </url>\n"
        + "  <url>\n    <loc>https://s.io/x</loc>\n  </url>\n"
        + TAIL
    )
    assert [item["loc"] for item in parse_sitemap(xml)] == ["https://s.io/m", "https://s.io/c", "https://s.io/x"]
```

## 58. task402, `test_rule21_read_all_returns_a_list`

Description of the task:

```text
"Implement class JsonLogWriter(path: str, max_lines: int, backups: int). max_lines must be an int >= 1 and backups an int >= 0 (bool excluded; ValueError otherwise). write(record: dict, now: int) -> None appends one line to path holding json.dumps of a copy of the record with an added 'ts' field equal to now, using sort_keys=True and a trailing newline; a non-dict record raises TypeError and a record that json cannot serialize (including one that holds a circular reference) raises TypeError before anything is written. When, after a write, the current file holds max_lines lines it rotates: path.<backups> is removed if present, then path.<k> is renamed to path.<k+1> for k from backups-1 down to 1, path is renamed to path.1, and the next write starts a new file. With backups == 0 the full file is simply deleted at rotation. The line count on construction is taken from the existing file when path already exists, so a writer reopened on a partially filled file continues it. read_all() -> list[dict] returns every record from path.<backups> down to path.1 and then the current file, so the list is oldest first, skipping files that do not exist; a line that is not valid JSON raises ValueError naming the file. count() -> int returns the number of lines currently in path (0 when absent). Example: with max_lines=2 and backups=1, after three writes at now=1,2,3 the file path.1 holds the records with ts 1 and 2, path holds ts 3, and read_all() returns them in the order 1, 2, 3."
```

Rule of the test. rule 21: read_all() -> list[dict] [...] so the list is oldest first

Test (helpers and imports of the file are in `suites/hplus/task402/test_hplus.py`):

```python
def test_rule21_read_all_returns_a_list(tmp_path):
    """Rule 21: read_all() -> list[dict] [...] so the list is oldest first"""
    w = JsonLogWriter(str(tmp_path / "l.log"), max_lines=5, backups=2)
    assert isinstance(w.read_all(), list)
    w.write({"a": 1}, now=3)
    assert isinstance(w.read_all(), list)
```

## 59. task069, `test_rule08_worked_example`

Description of the task:

```text
decode_jwt_header(token) decodes and returns the header of a JWT token, which is its first '.'-separated segment, base64url-encoded. JWT segments omit base64 '=' padding, so the decoder must re-add padding before decoding. The decoded header must be a JSON object; the function returns it as a dict. Raises ValueError if the token has no '.', the segment is not valid base64url, the content is not valid JSON, or the decoded JSON is not an object (e.g. a list, number, or string). No signature verification is performed. Example: decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") -> {"alg": "HS256"}
```

Rule of the test. rule 8: Example: decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") -> {"alg": "HS256"}

Test (helpers and imports of the file are in `suites/hplus/task069/test_hplus.py`):

```python
def test_rule08_worked_example():
    """Rule 8: Example: decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") -> {"alg": "HS256"}"""
    assert decode_jwt_header("eyJhbGciOiJIUzI1NiJ9.payload.sig") == {"alg": "HS256"}
```

## 60. task156, `test_rule07_zero_weight_is_accepted`

Description of the task:

```text
>-
  Implement `weighted_average(values, weights)` that returns the weighted
  arithmetic mean of `values` using `weights`, computed as
  sum(v_i * w_i) / sum(w_i), and returned as a float rounded to 6 decimal places
  using Python's built-in round. Both arguments are lists of numbers (ints or
  floats). Raise ValueError if `values` is empty, if `weights` is empty, or if
  the two lists have different lengths. Weights may be negative or zero
  individually, but if sum(weights) == 0 raise ValueError (message may be any
  string) rather than dividing by zero. The return value is always a float, even
  when the exact result is an integer. Worked example:
  values=[80, 90, 100], weights=[1, 2, 3] returns 93.333333 because
  (80*1 + 90*2 + 100*3) / (1+2+3) = 560/6 = 93.33333... rounded to 6 places.
  Note that plain (unweighted) mean of [80,90,100] would be 90.0, so the
  weighting must be applied.
```

Rule of the test. rule 7: or zero individually

Test (helpers and imports of the file are in `suites/hplus/task156/test_hplus.py`):

```python
def test_rule07_zero_weight_is_accepted():
    """Rule 7: or zero individually"""
    assert weighted_average([5, 9], [0, 2]) == 9.0
    assert weighted_average([3, 100, 7], [1, 0, 1]) == 5.0
```

