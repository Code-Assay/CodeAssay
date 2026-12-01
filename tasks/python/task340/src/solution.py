def _check(value, fails) -> None:
    if not callable(fails):
        raise TypeError("fails must be callable")
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("value must be an int")


def _halve(current: int) -> int:
    return current // 2 if current >= 0 else -((-current) // 2)


def _step(current: int) -> int:
    if current > 0:
        return current - 1
    if current < 0:
        return current + 1
    return current


def shrink_int_with_stats(value: int, fails) -> tuple:
    _check(value, fails)
    calls = 0

    def check(candidate: int) -> bool:
        nonlocal calls
        calls += 1
        return bool(fails(candidate))

    if not check(value):
        raise ValueError("fails(value) must be True")
    current = value
    while True:
        candidate = _halve(current)
        if candidate == current or not check(candidate):
            break
        current = candidate
    while True:
        candidate = _step(current)
        if candidate == current or not check(candidate):
            break
        current = candidate
    return current, calls


def shrink_int(value: int, fails) -> int:
    return shrink_int_with_stats(value, fails)[0]


def shrink_list(items: list, fails) -> list:
    if not callable(fails):
        raise TypeError("fails must be callable")
    current = list(items)
    if not fails(current):
        raise ValueError("fails(items) must be True")
    removed = True
    while removed:
        removed = False
        size = len(current) // 2
        while size >= 1 and not removed:
            for start in range(0, len(current), size):
                candidate = current[:start] + current[start + size:]
                if fails(candidate):
                    current = candidate
                    removed = True
                    break
            size //= 2
    for index, element in enumerate(current):
        if isinstance(element, int) and not isinstance(element, bool):
            def local(n, index=index):
                trial = list(current)
                trial[index] = n
                return fails(trial)
            current[index] = shrink_int(element, local)
    return current
