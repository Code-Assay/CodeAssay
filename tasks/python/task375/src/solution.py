import base64
import binascii
import re

_TOKEN68 = re.compile(r"[A-Za-z0-9\-._~+/]+=*")


def parse_authorization(header: str | None) -> tuple[str, str]:
    if not isinstance(header, str) or header == "":
        raise ValueError("missing or empty Authorization header")
    if " " not in header:
        raise ValueError("Authorization header has no space")
    scheme, _, rest = header.partition(" ")
    credentials = rest.lstrip(" ")
    if scheme == "":
        raise ValueError("empty scheme")
    if credentials == "":
        raise ValueError("empty credentials")
    return scheme.lower(), credentials


def extract_bearer(header: str | None) -> str:
    scheme, credentials = parse_authorization(header)
    if scheme != "bearer":
        raise ValueError(f"expected bearer scheme, got {scheme!r}")
    if not _TOKEN68.fullmatch(credentials):
        raise ValueError("token is not valid token68 text")
    return credentials


def parse_basic(header: str | None) -> tuple[str, str]:
    scheme, credentials = parse_authorization(header)
    if scheme != "basic":
        raise ValueError(f"expected basic scheme, got {scheme!r}")
    try:
        raw = base64.b64decode(credentials, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("credentials are not valid base64") from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("credentials are not valid UTF-8") from exc
    if ":" not in text:
        raise ValueError("basic credentials have no colon")
    user, _, password = text.partition(":")
    return user, password
