from src.solution import docstring_coverage


def test_rule04_source_without_definitions_gives_one():
    """Rule 4: returns 1.0 if there are none"""
    assert docstring_coverage("import os\ntotal = 3 + 4\n") == 1.0
    assert docstring_coverage("# only a comment\n") == 1.0
    assert docstring_coverage("values = [n * n for n in range(3)]\nprint(values)\n") == 1.0
