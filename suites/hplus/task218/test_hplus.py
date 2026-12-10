from src.solution import import_order_issues


def test_rule04_import_with_several_names_gives_one_entry_per_name():
    """Rule 4: import a, b gives two entries a and b with the same line"""
    assert import_order_issues("import os, abc\n") == ["line 1: abc is not sorted"]
    assert import_order_issues("import abc\nimport sys, os\n") == ["line 2: os is not sorted"]
    assert import_order_issues("import json, requests, sys\n") == [
        "line 1: sys is stdlib but follows a third-party import"
    ]


def test_rule05_dotted_import_is_one_entry_with_the_whole_name():
    """Rule 5: import a.b gives the entry a.b"""
    assert import_order_issues("import zope.interface\nimport zope.component\n") == [
        "line 2: zope.component is not sorted"
    ]
    assert import_order_issues("import xml.dom\nimport xml.etree\nimport os.path\n") == [
        "line 3: os.path is not sorted"
    ]


def test_rule06_from_import_gives_the_module_as_the_entry():
    """Rule 6: from a.b import c gives the entry a.b"""
    assert import_order_issues("from os import sep\nfrom os import path\n") == []
    assert import_order_issues("from flask.views import View\nfrom flask import Flask\n") == [
        "line 2: flask is not sorted"
    ]
    assert import_order_issues("from xml.dom import minidom\nfrom collections import abc\n") == [
        "line 2: collections is not sorted"
    ]


def test_rule07_relative_import_keeps_its_leading_dots():
    """Rule 7: a relative import gives its module with the leading dots, such as .util or . for from . import x"""
    assert import_order_issues("from .zeta import a\nfrom .alpha import b\n") == [
        "line 2: .alpha is not sorted"
    ]
    assert import_order_issues("from .util import a\nfrom . import b\n") == ["line 2: . is not sorted"]
    assert import_order_issues("from ..pkg import a\nfrom .. import b\n") == ["line 2: .. is not sorted"]


def test_rule10_module_that_starts_with_a_prefix_without_a_dot_is_not_local():
    """Rule 10: followed by a dot"""
    assert import_order_issues("import app.core\nimport apple\n", ("app",)) == [
        "line 2: apple is third-party but follows a local import"
    ]
    assert import_order_issues("import js.tools\nimport json\n", ("js",)) == [
        "line 2: json is stdlib but follows a local import"
    ]
    assert import_order_issues("from src.models import User\nimport srcset\n") == [
        "line 2: srcset is third-party but follows a local import"
    ]


def test_rule11_relative_import_is_local():
    """Rule 11: or when it is relative"""
    assert import_order_issues("from .models import User\nimport requests\n") == [
        "line 2: requests is third-party but follows a local import"
    ]
    assert import_order_issues("from .. import base\nimport json\n") == [
        "line 2: json is stdlib but follows a local import"
    ]
    assert import_order_issues("import requests\nfrom . import views\n") == []


def test_rule14_first_dotted_component_decides_the_stdlib_group():
    """Rule 14: the first dotted component"""
    assert import_order_issues("import requests\nimport os.path\n") == [
        "line 2: os.path is stdlib but follows a third-party import"
    ]
    assert import_order_issues("from xml.etree import ElementTree\nimport numpy\n") == []


def test_rule23_sorting_ignores_the_case_of_module_names():
    """Rule 23: compared case-insensitively"""
    assert import_order_issues("import attrs\nimport Babel\nimport click\n") == []
    assert import_order_issues("import Zope\nimport yaml\n") == ["line 2: yaml is not sorted"]


def test_rule25_sorting_compares_with_the_most_recent_entry_of_the_group():
    """Rule 25: the most recent earlier entry"""
    assert import_order_issues("import os\nimport abc\nimport json\n") == ["line 2: abc is not sorted"]
    assert import_order_issues("import requests\nimport flask\nimport numpy\n") == [
        "line 2: flask is not sorted"
    ]
