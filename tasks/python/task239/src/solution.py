import secrets

ALPHABETS = {
    "lower": "abcdefghijklmnopqrstuvwxyz",
    "upper": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "digit": "0123456789",
    "symbol": "!@#$%^&*()-_=+",
}
DEFAULT_CLASSES = ("lower", "upper", "digit", "symbol")


def _check_classes(classes) -> tuple[str, ...]:
    classes = tuple(classes)
    if not classes:
        raise ValueError("at least one class is required")
    for name in classes:
        if name not in ALPHABETS:
            raise ValueError(f"unknown class: {name}")
    if len(set(classes)) != len(classes):
        raise ValueError("duplicate class name")
    return classes


def generate_password(length: int, classes=DEFAULT_CLASSES, rng=None) -> str:
    classes = _check_classes(classes)
    if not isinstance(length, int) or isinstance(length, bool) or length < len(classes):
        raise ValueError("length must be an int of at least len(classes)")
    if rng is None:
        rng = secrets.SystemRandom()
    union = "".join(ALPHABETS[name] for name in classes)
    chars = [rng.choice(ALPHABETS[name]) for name in classes]
    chars.extend(rng.choice(union) for _ in range(length - len(classes)))
    rng.shuffle(chars)
    return "".join(chars)


def check_policy(password: str, classes=DEFAULT_CLASSES) -> list[str]:
    classes = _check_classes(classes)
    return [name for name in classes if not any(ch in ALPHABETS[name] for ch in password)]
