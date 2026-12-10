from src.solution import non_snake_case_functions


def test_rule02_nested_name_comes_before_a_later_top_level_name():
    """Rule 2: in source order (by line then column)"""
    nested_first = (
        "def outer():\n"
        "    def InnerBad():\n"
        "        pass\n"
        "def TopBad():\n"
        "    pass\n"
    )
    assert non_snake_case_functions(nested_first) == ["InnerBad", "TopBad"]
    method_first = (
        "class Tool:\n"
        "    def runFast(self):\n"
        "        def stepOne():\n"
        "            pass\n"
        "    def Stop(self):\n"
        "        pass\n"
        "def LoadAll():\n"
        "    pass\n"
    )
    assert non_snake_case_functions(method_first) == ["runFast", "stepOne", "Stop", "LoadAll"]
