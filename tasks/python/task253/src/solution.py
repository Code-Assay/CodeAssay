import re

_LABEL = re.compile(r"^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")


def validate_hostname(name: str) -> str:
    if not isinstance(name, str):
        raise TypeError("hostname must be a str")
    if not name.isascii():
        raise ValueError("hostname contains non-ASCII characters")
    if name.endswith("."):
        name = name[:-1]
    if not 1 <= len(name) <= 253:
        raise ValueError("hostname length must be 1 to 253 characters")
    labels = name.split(".")
    for label in labels:
        if not _LABEL.fullmatch(label):
            raise ValueError(f"invalid label: {label!r}")
    if not any(ch.isalpha() for ch in labels[-1]):
        raise ValueError("last label must contain a letter")
    return name.lower()


def is_subdomain_of(name: str, parent: str) -> bool:
    child = validate_hostname(name)
    parent = validate_hostname(parent)
    return child == parent or child.endswith("." + parent)


def split_domain(name: str) -> tuple[str, str]:
    host = validate_hostname(name)
    labels = host.split(".")
    if len(labels) < 2:
        raise ValueError("a single label has no registrable suffix")
    return ".".join(labels[:-2]), ".".join(labels[-2:])
