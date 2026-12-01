def _segments(text: str) -> list:
    return text.split("/")


def matches_pattern(pattern: str, value: str) -> bool:
    if not isinstance(pattern, str) or not isinstance(value, str):
        raise TypeError("pattern and value must be str")
    pats = _segments(pattern)
    for seg in pats:
        if "*" in seg and seg not in ("*", "**"):
            raise ValueError(f"unsupported wildcard segment: {seg!r}")
    vals = _segments(value)

    def match(pi: int, vi: int) -> bool:
        if pi == len(pats):
            return vi == len(vals)
        seg = pats[pi]
        if seg == "**":
            return any(match(pi + 1, k) for k in range(vi + 1, len(vals) + 1))
        if vi == len(vals):
            return False
        if seg == "*" or seg == vals[vi]:
            return match(pi + 1, vi + 1)
        return False

    return match(0, 0)


def _check_pattern(pattern: str) -> None:
    for seg in _segments(pattern):
        if "*" in seg and seg not in ("*", "**"):
            raise ValueError(f"unsupported wildcard segment: {seg!r}")


def _validate(policies: list) -> None:
    for rule in policies:
        if not isinstance(rule, dict) or rule.get("effect") not in ("allow", "deny"):
            raise ValueError("rule must have effect allow or deny")
        for key in ("actions", "resources"):
            value = rule.get(key)
            if not isinstance(value, list) or not all(isinstance(p, str) for p in value):
                raise ValueError(f"{key} must be a list of str")
            for pattern in value:
                _check_pattern(pattern)
        if "conditions" in rule and not isinstance(rule["conditions"], dict):
            raise ValueError("conditions must be a dict")


def explain(policies: list, action: str, resource: str, context: dict) -> list:
    if not isinstance(action, str) or not isinstance(resource, str):
        raise TypeError("action and resource must be str")
    if not isinstance(context, dict):
        raise TypeError("context must be a dict")
    _validate(policies)
    matched = []
    for index, rule in enumerate(policies):
        if not any(matches_pattern(p, action) for p in rule["actions"]):
            continue
        if not any(matches_pattern(p, resource) for p in rule["resources"]):
            continue
        conditions = rule.get("conditions", {})
        if all(key in context and context[key] == expected for key, expected in conditions.items()):
            matched.append((index, rule["effect"]))
    return matched


def evaluate(policies: list, action: str, resource: str, context: dict) -> bool:
    effects = [effect for _, effect in explain(policies, action, resource, context)]
    if "deny" in effects:
        return False
    return "allow" in effects
