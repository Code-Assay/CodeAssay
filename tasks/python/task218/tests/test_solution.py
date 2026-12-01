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
