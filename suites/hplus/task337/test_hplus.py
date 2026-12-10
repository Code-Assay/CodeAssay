from src.solution import flaky_signals


def test_rule01_functions_not_named_test_are_not_examined():
    """Rule 1: a def [...] whose name starts with test_"""
    source = (
        "def prepare():\n"
        "    time.sleep(2)\n"
        "def fetch_test_data():\n"
        "    return requests.get('u')\n"
        "class Checks:\n"
        "    def setup(self):\n"
        "        self.now = datetime.now()\n"
    )
    assert flaky_signals(source) == []
    source = (
        "def testing():\n"
        "    time.sleep(1)\n"
        "def test_real():\n"
        "    time.sleep(1)\n"
    )
    assert flaky_signals(source) == [(4, "test_real", "sleep")]


def test_rule02_async_def_tests_are_examined():
    """Rule 2: or async def"""
    source = "async def test_fetch():\n    stamp = time.time()\n"
    assert flaky_signals(source) == [(2, "test_fetch", "clock")]
    source = (
        "class TestApi:\n"
        "    async def test_ping(self):\n"
        "        requests.get('u')\n"
    )
    assert flaky_signals(source) == [(3, "TestApi.test_ping", "network")]


def test_rule04_tests_directly_inside_a_class_are_examined():
    """Rule 4: or directly inside a class"""
    source = (
        "class TestQueue:\n"
        "    size = 4\n"
        "    def test_push(self):\n"
        "        time.sleep(3)\n"
    )
    result = flaky_signals(source)
    assert [(line, signal) for line, _, signal in result] == [(4, "sleep")]
    source = (
        "class Checks:\n"
        "    def test_stamp(self):\n"
        "        return date.today()\n"
    )
    result = flaky_signals(source)
    assert [(line, signal) for line, _, signal in result] == [(3, "clock")]


def test_rule06_class_tests_are_named_class_dot_test():
    """Rule 6: (qualified as Class.test_name)"""
    source = (
        "class TestQueue:\n"
        "    def test_push(self):\n"
        "        time.sleep(3)\n"
        "class Checks:\n"
        "    def test_stamp(self):\n"
        "        return date.today()\n"
    )
    names = [name for _, name, _ in flaky_signals(source)]
    assert names == ["TestQueue.test_push", "Checks.test_stamp"]


def test_rule08_calls_inside_lambda_expressions_are_reported():
    """Rule 8: lambda expressions"""
    source = (
        "def test_cb():\n"
        "    stamp = lambda: datetime.now()\n"
        "    run(lambda url: requests.get(url))\n"
    )
    assert flaky_signals(source) == [(2, "test_cb", "clock"), (3, "test_cb", "network")]


def test_rule11_nested_async_def_is_not_walked():
    """Rule 11: or async def, including the methods of a nested class)"""
    source = (
        "def test_outer():\n"
        "    async def inner():\n"
        "        time.sleep(2)\n"
        "    run(inner())\n"
    )
    assert flaky_signals(source) == []
    source = (
        "def test_k():\n"
        "    class K:\n"
        "        async def m(self):\n"
        "            await asyncio.sleep(1)\n"
        "    assert K\n"
    )
    assert flaky_signals(source) == []


def test_rule14_asyncio_sleep_is_a_sleep_signal():
    """Rule 14: or asyncio"""
    source = (
        "def test_wait():\n"
        "    loop = make_loop()\n"
        "    loop.run_until_complete(asyncio.sleep(0.5))\n"
    )
    assert flaky_signals(source) == [(3, "test_wait", "sleep")]
    source = "def test_pause():\n    asyncio.sleep(2)\n"
    assert flaky_signals(source) == [(2, "test_pause", "sleep")]


def test_rule15_random_random_without_seed_is_reported():
    """Rule 15: signal 'random' when a call's callee is the attribute random"""
    source = "def test_p():\n    value = random.random()\n    assert value < 1\n"
    assert flaky_signals(source) == [(2, "test_p", "random")]


def test_rule16_random_randint_without_seed_is_reported():
    """Rule 16: randint"""
    source = "def test_q():\n    low = 10\n    n = random.randint(low, 20)\n"
    assert flaky_signals(source) == [(3, "test_q", "random")]


def test_rule17_random_choice_without_seed_is_reported():
    """Rule 17: choice"""
    source = "def test_pick():\n    letter = random.choice('abc')\n"
    assert flaky_signals(source) == [(2, "test_pick", "random")]


def test_rule18_random_shuffle_without_seed_is_reported():
    """Rule 18: or shuffle on the name random"""
    source = "def test_deck():\n    cards = [1, 2, 3]\n    random.shuffle(cards)\n"
    assert flaky_signals(source) == [(3, "test_deck", "random")]


def test_rule20_seed_after_the_call_does_not_count():
    """Rule 20: earlier"""
    source = (
        "def test_late_seed():\n"
        "    values = [3, 1, 2]\n"
        "    random.shuffle(values)\n"
        "    assert values\n"
        "    random.seed(9)\n"
    )
    assert flaky_signals(source) == [(3, "test_late_seed", "random")]


def test_rule21_seed_outside_the_test_body_does_not_count():
    """Rule 21: in the same test body"""
    source = (
        "def test_one():\n"
        "    random.seed(1)\n"
        "def test_two():\n"
        "    random.random()\n"
    )
    assert flaky_signals(source) == [(4, "test_two", "random")]
    source = (
        "random.seed(3)\n"
        "def test_roll():\n"
        "    assert random.randint(1, 6) > 0\n"
    )
    assert flaky_signals(source) == [(3, "test_roll", "random")]


def test_rule22_seed_on_the_same_line_does_not_count():
    """Rule 22: (earlier meaning a smaller line number)"""
    source = "def test_same():\n    random.seed(4); random.shuffle(deck)\n"
    assert flaky_signals(source) == [(2, "test_same", "random")]
    source = "def test_swap():\n    n = random.randint(1, 3); random.seed(8)\n"
    assert flaky_signals(source) == [(2, "test_swap", "random")]


def test_rule25_datetime_utcnow_is_a_clock_signal():
    """Rule 25: datetime.utcnow"""
    source = "def test_stamp():\n    record = {}\n    record['at'] = datetime.utcnow()\n"
    assert flaky_signals(source) == [(3, "test_stamp", "clock")]


def test_rule35_signals_of_one_line_are_sorted_by_signal():
    """Rule 35: then signal"""
    source = "def test_mix():\n    requests.get(url); time.sleep(1); datetime.now()\n"
    assert flaky_signals(source) == [
        (2, "test_mix", "clock"),
        (2, "test_mix", "network"),
        (2, "test_mix", "sleep"),
    ]
    source = "def test_rows():\n    for row in set(rows): requests.get(row)\n"
    assert flaky_signals(source) == [(2, "test_rows", "network"), (2, "test_rows", "order")]
