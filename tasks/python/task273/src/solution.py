import os


class SandboxEscape(ValueError):
    """The requested path resolves outside the sandbox root."""


def is_inside(root: str, path: str) -> bool:
    root_real = os.path.realpath(root)
    path_real = os.path.realpath(path)
    return path_real == root_real or path_real.startswith(root_real.rstrip(os.sep) + os.sep)


def resolve_in_sandbox(root: str, user_path: str) -> str:
    if not isinstance(root, str) or not isinstance(user_path, str):
        raise TypeError("root and user_path must be str")
    if "\x00" in user_path or "\x00" in root:
        raise ValueError("path contains a NUL character")
    root_real = os.path.realpath(root)
    relative = user_path.lstrip("/").lstrip(os.sep)
    candidate = os.path.realpath(os.path.join(root_real, relative))
    if not is_inside(root_real, candidate):
        raise SandboxEscape(f"{user_path!r} resolves outside {root!r}")
    return candidate
