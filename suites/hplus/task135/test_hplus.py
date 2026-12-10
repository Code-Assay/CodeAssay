from src.solution import unused_imports


def test_rule04_names_come_in_source_order():
    """Rule 4: in source order"""
    assert unused_imports("import zlib\nimport abc\n") == ["zlib", "abc"]
    nested = "try:\n    import ujson\nexcept ImportError:\n    pass\nimport csv\n"
    assert unused_imports(nested) == ["ujson", "csv"]


def test_rule05_name_inside_string_literal_is_not_a_use():
    """Rule 5: a name that appears merely inside a string literal [...] does NOT count as usage"""
    assert unused_imports("import json\nlabel = 'json'\n") == ["json"]
    assert unused_imports('from math import floor\nprint("floor of x")\n') == ["floor"]


def test_rule11_worked_examples():
    r'''Rule 11: Example: 'import os\nimport sys\nprint(os.getcwd())' -> ['sys']. Example: 'import re\ns = "re.compile"' -> ['re']'''
    assert unused_imports('import os\nimport sys\nprint(os.getcwd())') == ['sys']
    assert unused_imports('import re\ns = "re.compile"') == ['re']
