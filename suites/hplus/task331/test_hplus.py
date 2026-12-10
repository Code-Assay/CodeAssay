from src.solution import debug_leftovers


def test_rule02_call_in_function_inside_function_is_reported():
    """Rule 2: including nested functions"""
    src = "def outer():\n    def inner():\n        print('x')\n    return inner\n"
    assert debug_leftovers(src) == [(3, "print")]
    src = "def a():\n    x = 1\n    def b():\n        def c():\n            pdb.set_trace()\n"
    assert debug_leftovers(src) == [(5, "set_trace")]


def test_rule03_statement_in_class_body_is_reported():
    """Rule 3: including [...] classes"""
    assert debug_leftovers("class Config:\n    level = 3\n    breakpoint()\n") == [(3, "breakpoint")]
    assert debug_leftovers("class Outer:\n    class Inner:\n        print('loading')\n") == [(3, "print")]


def test_rule04_call_in_method_is_reported():
    """Rule 4: including [...] and methods"""
    src = "class Job:\n    def run(self):\n        pdb.set_trace()\n        return 1\n"
    assert debug_leftovers(src) == [(3, "set_trace")]
    src = "class Job:\n    name = 'j'\n\n    def stop(self):\n        print(self.name)\n"
    assert debug_leftovers(src) == [(5, "print")]


def test_rule07_attribute_named_print_is_not_reported():
    """Rule 7: whose callee is the name print"""
    assert debug_leftovers("console.print('x')\n") == []
    assert debug_leftovers("self.printer.print(page)\nprint(page)\n") == [(2, "print")]


def test_rule10_attribute_named_breakpoint_is_not_reported():
    """Rule 10: to the name breakpoint"""
    assert debug_leftovers("debugger.breakpoint()\n") == []
    assert debug_leftovers("self.breakpoint(3)\nbreakpoint()\n") == [(2, "breakpoint")]


def test_rule15_from_import_of_pdb_is_reported():
    """Rule 15: or from-import"""
    assert debug_leftovers("from pdb import post_mortem\n") == [(1, "import")]
    assert debug_leftovers("x = 1\nfrom pdb import set_trace, pm\n") == [(2, "import")]


def test_rule16_import_of_ipdb_is_reported():
    """Rule 16: that imports the module pdb or ipdb"""
    assert debug_leftovers("import ipdb\n") == [(1, "import")]
    assert debug_leftovers("import os\nimport ipdb\n") == [(2, "import")]


def test_rule17_dotted_module_names_are_reported():
    """Rule 17: including dotted forms like pdb.something"""
    assert debug_leftovers("import pdb.helpers\n") == [(1, "import")]
    assert debug_leftovers("from pdb.helpers import run\n") == [(1, "import")]


def test_rule18_import_with_alias_is_reported():
    """Rule 18: and aliases"""
    assert debug_leftovers("import pdb as dbg\n") == [(1, "import")]
    assert debug_leftovers("y = 2\nfrom pdb import set_trace as st\n") == [(2, "import")]


def test_rule20_entries_of_one_line_are_ordered_by_kind():
    """Rule 20: and then by kind"""
    assert debug_leftovers("print(0); breakpoint()\n") == [(1, "breakpoint"), (1, "print")]
    src = "x = 1\npdb.set_trace(); print(x); import pdb\n"
    assert debug_leftovers(src) == [(2, "import"), (2, "print"), (2, "set_trace")]
