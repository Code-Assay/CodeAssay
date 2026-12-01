import os
import secrets
import shutil


class Workspace:
    kept: list = []

    def __init__(self, root: str, keep: bool = False):
        if not os.path.isdir(root):
            raise FileNotFoundError(root)
        self.root = os.path.abspath(root)
        self.keep = keep
        self.path = None
        self._active = False

    def __enter__(self):
        while True:
            candidate = os.path.join(self.root, f"ws-{secrets.token_hex(4)}")
            try:
                os.mkdir(candidate)
            except FileExistsError:
                continue
            break
        self.path = candidate
        self._active = True
        return self

    def __exit__(self, exc_type, exc, tb):
        self._active = False
        if self.keep or exc_type is not None:
            Workspace.kept.append(self.path)
        else:
            shutil.rmtree(self.path)
        return False

    def _resolve(self, rel: str) -> str:
        if not self._active:
            raise RuntimeError("workspace is not active")
        if os.path.isabs(rel):
            raise ValueError("path must be relative")
        full = os.path.realpath(os.path.join(self.path, rel))
        base = os.path.realpath(self.path)
        if full != base and not full.startswith(base + os.sep):
            raise ValueError("path escapes the workspace")
        return full

    def write(self, rel: str, text: str) -> str:
        full = self._resolve(rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(text)
        return full

    def read(self, rel: str) -> str:
        with open(self._resolve(rel), "r", encoding="utf-8") as fh:
            return fh.read()

    def listing(self) -> list:
        if not self._active:
            raise RuntimeError("workspace is not active")
        found = []
        for dirpath, _, filenames in os.walk(self.path):
            for name in filenames:
                rel = os.path.relpath(os.path.join(dirpath, name), self.path)
                found.append(rel.replace(os.sep, "/"))
        return sorted(found)
