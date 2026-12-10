from src.solution import magic_numbers


def test_rule10_true_and_false_are_not_reported():
    """Rule 10: True and False are not numbers"""
    assert magic_numbers("ready = True\ndone = False\n", set()) == []
    assert magic_numbers("flag = not True\ncount = 6\n", {7}) == [(2, 8, "6")]


def test_rule18_annotated_module_constant_is_skipped():
    """Rule 18: or AnnAssign"""
    assert magic_numbers("SCALE: float = 2.5\n") == []
    assert magic_numbers("TIMEOUT: int = 45\nretries = 5\n") == [(2, 10, "5")]


def test_rule19_one_lower_case_target_among_several_is_not_skipped():
    """Rule 19: whose targets are all"""
    assert magic_numbers("WIDTH = depth = 7\n") == [(1, 16, "7")]
    assert magic_numbers("low = HIGH = 12\n") == [(1, 13, "12")]


def test_rule20_tuple_target_of_upper_case_names_is_not_skipped():
    """Rule 20: plain names [...] (a tuple target [...] is not skipped"""
    assert magic_numbers("ROWS, COLS = 8, 12\n") == [(1, 13, "8"), (1, 16, "12")]
    assert magic_numbers("(LOW, HIGH) = (3, 9)\n") == [(1, 15, "3"), (1, 18, "9")]


def test_rule22_upper_case_assignment_in_function_body_is_not_skipped():
    """Rule 22: the same assignment inside a function [...] body is not skipped"""
    assert magic_numbers("def setup():\n    RETRIES = 5\n    return RETRIES\n") == [(2, 14, "5")]
    assert magic_numbers("def g():\n    LIMIT: int = 30\n") == [(2, 17, "30")]


def test_rule23_upper_case_assignment_in_class_body_is_not_skipped():
    """Rule 23: or class body is not skipped"""
    src = "class Config:\n    PORT = 8080\n    DEBUG_LEVEL: int = 3\n"
    assert magic_numbers(src) == [(2, 11, "8080"), (3, 23, "3")]


def test_rule29_slice_bounds_are_skipped():
    """Rule 29: including slice bounds"""
    assert magic_numbers("tail = rows[7:]\nstep = rows[::3]\n") == []
    assert magic_numbers("part = rows[5:25] + 9\n") == [(1, 20, "9")]


def test_rule30_tuple_indexes_are_skipped():
    """Rule 30: and tuple indexes"""
    assert magic_numbers("cell = grid[3, 4]\n") == []
    assert magic_numbers("v = cube[5, 6, 7] * 8\n") == [(1, 20, "8")]


def test_rule31_subscripted_value_is_checked():
    """Rule 31: (the subscripted value itself is still checked)"""
    assert magic_numbers("pick = (base + 12)[0]\n") == [(1, 15, "12")]
    assert magic_numbers("item = [10, 20, 30][i]\n") == [(1, 8, "10"), (1, 12, "20"), (1, 16, "30")]


def test_rule33_class_body_is_checked():
    """Rule 33: class bodies"""
    src = "class Shape:\n    sides = 4\n    def area(self):\n        return self.w * 3\n"
    assert magic_numbers(src) == [(2, 12, "4"), (4, 24, "3")]


def test_rule34_nested_function_is_checked():
    """Rule 34: nested functions"""
    src = "def make():\n    def helper(v):\n        return v + 12\n    return helper\n"
    assert magic_numbers(src) == [(3, 19, "12")]
    deeper = "def a():\n    def b():\n        def c():\n            return 9\n        return c\n    return b\n"
    assert magic_numbers(deeper) == [(4, 19, "9")]


def test_rule35_result_is_sorted_by_line():
    """Rule 35: The result is sorted by (line"""
    assert magic_numbers("@retry(5)\ndef job():\n    return 6\n") == [(1, 7, "5"), (3, 11, "6")]
    assert magic_numbers("run(key=8,\n    *[9])\n") == [(1, 8, "8"), (2, 6, "9")]


def test_rule36_literals_of_one_line_are_sorted_by_col():
    """Rule 36: sorted by ([...] col)"""
    assert magic_numbers("send(port=80, *[443])\n") == [(1, 10, "80"), (1, 16, "443")]
    assert magic_numbers("d = {3: 4, 5: 6}\n") == [(1, 5, "3"), (1, 8, "4"), (1, 11, "5"), (1, 14, "6")]
