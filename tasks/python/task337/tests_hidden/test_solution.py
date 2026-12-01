import textwrap

import pytest

from src.solution import flaky_signals


def check(text):
    return flaky_signals(textwrap.dedent(text).lstrip("\n"))


def test_worked_examples():
    assert flaky_signals("import time\ndef test_x():\n    time.sleep(1)\n") == [(3, "test_x", "sleep")]
    assert flaky_signals("import random\ndef test_y():\n    random.seed(1)\n    random.random()\n") == []


def test_invalid_source_and_non_str():
    with pytest.raises(SyntaxError):
        flaky_signals("def test_a(:")
    with pytest.raises(TypeError):
        flaky_signals(b"x")


def test_clock_and_network_signals():
    assert check("""
    def test_c():
        now = datetime.now()
        stamp = time.time()
        today = date.today()
        requests.get("http://x")
        urllib.request.urlopen("http://x")
        socket.create_connection(("h", 1))
    """) == [(2, "test_c", "clock"), (3, "test_c", "clock"), (4, "test_c", "clock"),
             (5, "test_c", "network"), (6, "test_c", "network"), (7, "test_c", "network")]


def test_set_iteration_signals_order():
    assert check("""
    def test_o():
        for a in {1, 2}:
            pass
        for b in set(items):
            pass
        for c in sorted(set(items)):
            pass
    """) == [(2, "test_o", "order"), (4, "test_o", "order")]


def test_lookalike_names_are_not_signals():
    assert check("""
    def test_l():
        mytime.sleep(1)
        randomizer.random()
        obj.datetime.now()
        get("x")
    """) == []


def test_nested_blocks_inside_test_are_scanned():
    assert check("""
    def test_n():
        if True:
            try:
                time.sleep(0.1)
            finally:
                pass
    """) == [(4, "test_n", "sleep")]


def test_bare_calls_and_nested_definitions_after_a_signal():
    source = (
        "import time\n"
        "def test_a():\n"
        "    sleep(1)\n"
        "    time.sleep(1)\n"
        "    def helper():\n"
        "        time.sleep(2)\n"
        "    class Inner:\n"
        "        pass\n"
    )
    assert flaky_signals(source) == [(4, "test_a", "sleep")]


def test_nested_class_body_is_walked_but_its_methods_are_not():
    source = (
        "def test_a():\n"
        "    class K:\n"
        "        stamp = time.time()\n"
        "        def m(self):\n"
        "            time.sleep(1)\n"
        "    assert K.stamp\n"
    )
    assert flaky_signals(source) == [(3, "test_a", "clock")]
