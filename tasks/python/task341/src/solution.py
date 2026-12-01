import difflib
import os


class GoldenResult:
    def __init__(self, matched: bool, diff: list, created: bool = False, updated: bool = False) -> None:
        self.matched = matched
        self.diff = diff
        self.created = created
        self.updated = updated

    def __repr__(self) -> str:
        return f"GoldenResult(matched={self.matched}, created={self.created}, updated={self.updated})"


def _normalize(text: str) -> str:
    lines = [line.rstrip(" \t") for line in text.split("\n")]
    cleaned = "\n".join(lines)
    if cleaned == "" or cleaned.strip("\n") == "":
        return ""
    return cleaned.rstrip("\n") + "\n"


def compare_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> GoldenResult:
    if not isinstance(actual, str):
        raise TypeError("actual must be a str")
    wanted = _normalize(actual) if normalize else actual
    if not os.path.exists(golden_path):
        if not update:
            raise FileNotFoundError(golden_path)
        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(wanted)
        return GoldenResult(True, [], created=True)
    with open(golden_path, "r", encoding="utf-8", newline=None if normalize else "") as fh:
        golden = fh.read()
    if normalize:
        golden = _normalize(golden)
    if golden == wanted:
        return GoldenResult(True, [])
    diff = list(difflib.unified_diff(golden.splitlines(), wanted.splitlines(),
                                     fromfile="golden", tofile="actual", lineterm=""))
    if update:
        with open(golden_path, "w", encoding="utf-8", newline="") as fh:
            fh.write(wanted)
        return GoldenResult(False, diff, updated=True)
    return GoldenResult(False, diff)


def assert_golden(actual: str, golden_path: str, update: bool = False, normalize: bool = True) -> None:
    result = compare_golden(actual, golden_path, update, normalize)
    if not result.matched:
        raise AssertionError("\n".join(result.diff))
    return None
