from src.solution import check_policy, generate_password


class FirstAndReverse:
    """Deterministic stand-in: choice returns the first element, shuffle reverses."""

    def choice(self, seq):
        return seq[0]

    def shuffle(self, items):
        items.reverse()


class LastAndReverse:
    """Deterministic stand-in: choice returns the last element, shuffle reverses."""

    def choice(self, seq):
        return seq[-1]

    def shuffle(self, items):
        items.reverse()


class FirstRecorder:
    """choice records the sequence it is given and returns its first element, shuffle changes nothing."""

    def __init__(self):
        self.seen = []

    def choice(self, seq):
        self.seen.append("".join(seq))
        return seq[0]

    def shuffle(self, items):
        pass


def test_rule02_upper_alphabet():
    """Rule 2: upper = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"""
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for ch in alphabet:
        assert check_policy(ch, ("upper",)) == []
    assert check_policy(chr(0xC9), ("upper",)) == ["upper"]
    rng = FirstRecorder()
    assert generate_password(3, ("upper",), rng) == "AAA"
    assert rng.seen and all(seq == alphabet for seq in rng.seen)


def test_rule04_symbol_alphabet():
    """Rule 4: symbol = '!@#$%^&*()-_=+'"""
    alphabet = "!@#$%^&*()-_=+"
    for ch in alphabet:
        assert check_policy(ch, ("symbol",)) == []
    for ch in "?~/.,;:[]{}<>|'\"\\` ":
        assert check_policy(ch, ("symbol",)) == ["symbol"]
    rng = FirstRecorder()
    assert generate_password(2, ("symbol",), rng) == "!!"
    assert rng.seen and all(seq == alphabet for seq in rng.seen)


def test_rule05_rng_can_be_left_out():
    """Rule 5: rng defaults to secrets.SystemRandom()"""
    for password in (generate_password(9, ("digit", "upper")), generate_password(9, ("digit", "upper"), None)):
        assert isinstance(password, str)
        assert len(password) == 9


def test_rule09_union_holds_only_the_requested_alphabets():
    """Rule 9: union is the concatenation of the requested class alphabets"""
    assert generate_password(5, ("lower", "digit"), LastAndReverse()) == "9999z"
    assert generate_password(4, ("upper",), LastAndReverse()) == "ZZZZ"


def test_rule10_union_follows_the_order_of_the_classes():
    """Rule 10: the concatenation of the requested class alphabets in the given order"""
    assert generate_password(4, ("digit", "lower"), FirstAndReverse()) == "00a0"
    assert generate_password(5, ("symbol", "upper", "lower"), FirstAndReverse()) == "!!aA!"


def test_rule20_missing_classes_are_reported_in_the_given_order():
    """Rule 20: the names of the requested classes, in the given order"""
    assert check_policy("7", ("upper", "symbol", "digit", "lower")) == ["upper", "symbol", "lower"]
    assert check_policy("", ("symbol", "lower", "digit")) == ["symbol", "lower", "digit"]
    assert check_policy("Q", ("upper", "lower", "digit")) == ["lower", "digit"]
