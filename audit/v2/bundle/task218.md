# task218: Import Order Checker

## Description

import_order_issues(source: str, local_prefixes: tuple[str, ...] = ('src',)) -> list[str] parses a string of Python source with the ast module and checks the order of the module-level import statements that appear before the first statement that is not an import; a module docstring (a string expression as the first statement) is skipped, and imports inside functions, classes, or after the first other statement are not checked. Each imported module is one entry: import a, b gives two entries a and b with the same line, import a.b gives the entry a.b, from a.b import c gives the entry a.b, and a relative import gives its module with the leading dots, such as .util or . for from . import x. Each entry belongs to one group: 'local' when the module equals a local prefix or starts with a local prefix followed by a dot, or when it is relative (this check comes first); otherwise 'stdlib' when the first dotted component is in sys.stdlib_module_names; otherwise 'third-party'. The expected group order is stdlib, then third-party, then local. Entries are checked in source order and produce messages with N the 1-based line of the import statement. If the group of an entry comes earlier in the expected order than the group of the entry immediately before it, report 'line N: <module> is <group> but follows a <group> import' with the entry's group first and the previous entry's group second. If the module name of an entry, compared case-insensitively, is less than the module name of the most recent earlier entry of the same group, report 'line N: <module> is not sorted'. An entry can produce both messages, group message first. An entry from __future__ is exempt from both checks; if any non-future entry appears before it, report 'line N: __future__ import not first' instead. Invalid source raises SyntaxError (the exception from ast.parse propagates). Example: import_order_issues('import sys\nimport requests\nimport os\nfrom src.util import helper\n') -> ['line 3: os is stdlib but follows a third-party import', 'line 3: os is not sorted'] because os is stdlib and follows requests, which is third-party, and os sorts before sys, the previous stdlib entry.

## Reference solution (src/solution.py)

```python
from __future__ import annotations

import ast
import sys

_ORDER = {"stdlib": 0, "third-party": 1, "local": 2}


def _entries(tree: ast.Module) -> list[tuple[int, str]]:
    """(line, module) for each module-level import entry before the first other statement."""
    body = tree.body
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    found: list[tuple[int, str]] = []
    for stmt in body:
        if isinstance(stmt, ast.Import):
            found.extend((stmt.lineno, alias.name) for alias in stmt.names)
        elif isinstance(stmt, ast.ImportFrom):
            found.append((stmt.lineno, "." * stmt.level + (stmt.module or "")))
        else:
            break
    return found


def _group(module: str, local_prefixes: tuple[str, ...]) -> str:
    if module.startswith("."):
        return "local"
    for prefix in local_prefixes:
        if module == prefix or module.startswith(prefix + "."):
            return "local"
    if module.split(".")[0] in sys.stdlib_module_names:
        return "stdlib"
    return "third-party"


def import_order_issues(source: str, local_prefixes: tuple[str, ...] = ("src",)) -> list[str]:
    tree = ast.parse(source)
    issues: list[str] = []
    previous_group: str | None = None
    last_in_group: dict[str, str] = {}
    seen_non_future = False
    for line, module in _entries(tree):
        if module == "__future__":
            if seen_non_future:
                issues.append(f"line {line}: __future__ import not first")
            continue
        seen_non_future = True
        group = _group(module, local_prefixes)
        if previous_group is not None and _ORDER[group] < _ORDER[previous_group]:
            issues.append(f"line {line}: {module} is {group} but follows a {previous_group} import")
        last = last_in_group.get(group)
        if last is not None and module.lower() < last.lower():
            issues.append(f"line {line}: {module} is not sorted")
        previous_group = group
        last_in_group[group] = module
    return issues
```

## Full test suite (tests/test_solution.py)

```python
from textwrap import dedent

import pytest

from src.solution import import_order_issues


def test_example_from_description():
    src = "import sys\nimport requests\nimport os\nfrom src.util import helper\n"
    assert import_order_issues(src) == [
        "line 3: os is stdlib but follows a third-party import",
        "line 3: os is not sorted",
    ]


def test_well_ordered_module_has_no_issues():
    src = dedent(
        """
        from __future__ import annotations

        import json
        import os.path
        from typing import Any

        import numpy
        import requests

        from src import util
        from src.models import User

        x = 1
        """
    )
    assert import_order_issues(src) == []


def test_empty_module_and_no_imports():
    assert import_order_issues("") == []
    assert import_order_issues("x = 1\nimport os\n") == []


def test_sorting_is_case_insensitive():
    assert import_order_issues("import numpy\nimport Pandas\n") == []
    assert import_order_issues("import pandas\nimport Numpy\n") == ["line 2: Numpy is not sorted"]
    assert import_order_issues("import os\nimport os\n") == []


def test_future_import_must_come_first():
    assert import_order_issues("from __future__ import annotations\nimport os\n") == []
    src = "import os\nfrom __future__ import annotations\nimport sys\n"
    assert import_order_issues(src) == ["line 2: __future__ import not first"]
    two = "from __future__ import annotations\nfrom __future__ import division\nimport os\n"
    assert import_order_issues(two) == []


def test_local_prefixes_parameter():
    src = "import myapp.core\nimport os\n"
    assert import_order_issues(src, ("myapp",)) == [
        "line 2: os is stdlib but follows a local import"
    ]
    assert import_order_issues(src) == ["line 2: os is stdlib but follows a third-party import"]
    assert import_order_issues("import src\nimport srcx\n") == [
        "line 2: srcx is third-party but follows a local import"
    ]


def test_only_imports_before_first_other_statement_are_checked():
    src = dedent(
        '''
        """Module docstring."""
        import sys
        import os

        VALUE = 1
        import requests
        import abc

        def f():
            import zlib
            import argparse
        '''
    )
    assert import_order_issues(src) == ["line 4: os is not sorted"]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        import_order_issues("import os\nimport\n")


def test_indentation_error_raises_syntax_error():
    with pytest.raises(SyntaxError):
        import_order_issues("import os\n  import sys\n")


def test_relative_dotted_and_comma_imports():
    src = "from . import a\nfrom .util import b\nimport os.path\nimport sys, abc\n"
    assert import_order_issues(src) == [
        "line 3: os.path is stdlib but follows a local import",
        "line 4: abc is not sorted",
    ]


def test_group_message_uses_immediately_preceding_import():
    src = "import os\nimport src.a\nimport requests\nimport sys\n"
    assert import_order_issues(src) == [
        "line 3: requests is third-party but follows a local import",
        "line 4: sys is stdlib but follows a third-party import",
    ]
    ok = "import os\nimport src.a\nimport src.b\n"
    assert import_order_issues(ok) == []


def test_both_messages_for_one_entry_group_first():
    src = "from src.b import x\nfrom src.a import y\nimport zlib\nimport json\n"
    assert import_order_issues(src) == [
        "line 2: src.a is not sorted",
        "line 3: zlib is stdlib but follows a local import",
        "line 4: json is not sorted",
    ]


def test_local_prefix_check_comes_before_stdlib_check():
    src = "import os\nimport json\n"
    assert import_order_issues(src, ("json",)) == []
    assert import_order_issues("import json\nimport os\n", ("json",)) == [
        "line 2: os is stdlib but follows a local import"
    ]


def test_issues_after_a_future_import_are_still_reported():
    src = "from __future__ import annotations\nimport src.thing\nimport os\n"
    issues = import_order_issues(src)
    assert any(issue.startswith("line 3:") for issue in issues)
```
