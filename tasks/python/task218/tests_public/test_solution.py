from textwrap import dedent

import pytest

from src.solution import import_order_issues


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


def test_sorting_is_case_insensitive():
    assert import_order_issues("import numpy\nimport Pandas\n") == []
    assert import_order_issues("import pandas\nimport Numpy\n") == ["line 2: Numpy is not sorted"]
    assert import_order_issues("import os\nimport os\n") == []


def test_local_prefixes_parameter():
    src = "import myapp.core\nimport os\n"
    assert import_order_issues(src, ("myapp",)) == [
        "line 2: os is stdlib but follows a local import"
    ]
    assert import_order_issues(src) == ["line 2: os is stdlib but follows a third-party import"]
    assert import_order_issues("import src\nimport srcx\n") == [
        "line 2: srcx is third-party but follows a local import"
    ]


def test_invalid_source_raises_syntax_error():
    with pytest.raises(SyntaxError):
        import_order_issues("import os\nimport\n")


def test_relative_dotted_and_comma_imports():
    src = "from . import a\nfrom .util import b\nimport os.path\nimport sys, abc\n"
    assert import_order_issues(src) == [
        "line 3: os.path is stdlib but follows a local import",
        "line 4: abc is not sorted",
    ]


def test_both_messages_for_one_entry_group_first():
    src = "from src.b import x\nfrom src.a import y\nimport zlib\nimport json\n"
    assert import_order_issues(src) == [
        "line 2: src.a is not sorted",
        "line 3: zlib is stdlib but follows a local import",
        "line 4: json is not sorted",
    ]


def test_issues_after_a_future_import_are_still_reported():
    src = "from __future__ import annotations\nimport src.thing\nimport os\n"
    issues = import_order_issues(src)
    assert any(issue.startswith("line 3:") for issue in issues)
