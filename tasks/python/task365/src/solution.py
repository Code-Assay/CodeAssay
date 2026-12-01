import re

_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class MissingSecret(KeyError):
    """One or more required keys are absent."""


def _parse_value(raw: str, line_no: int) -> str:
    raw = raw.strip()
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"'):
            raise ValueError(f"line {line_no}: unterminated double quote")
        return raw[1:-1].replace('\\"', '"').replace("\\n", "\n")
    if raw.startswith("'"):
        if len(raw) < 2 or not raw.endswith("'"):
            raise ValueError(f"line {line_no}: unterminated single quote")
        return raw[1:-1]
    return raw.split(" #", 1)[0].rstrip()


def load_secrets(text: str, required: list, allowed_prefixes: tuple = ("APP_",)) -> dict:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    config: dict = {}
    for line_no, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("export "):
            stripped = stripped[len("export "):].lstrip()
        key, sep, raw = stripped.partition("=")
        key = key.strip()
        if not sep or not _KEY.match(key):
            raise ValueError(f"line {line_no}: expected KEY=VALUE")
        value = _parse_value(raw, line_no)
        if any(key.startswith(prefix) for prefix in allowed_prefixes):
            config[key] = value
    missing = sorted(name for name in required if name not in config)
    if missing:
        raise MissingSecret(", ".join(missing))
    return config


def redact(config: dict) -> dict:
    return {key: (value[:2] + "***" if len(value) >= 3 else "***") for key, value in config.items()}
