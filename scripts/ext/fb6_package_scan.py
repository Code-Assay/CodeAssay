#!/usr/bin/env python3
"""Scan a built results package for content that must not leave the machine of the study.

    .venv/bin/python scripts/ext/fb6_package_scan.py --package <folder> --out <file.csv> [--terms <file>]

Built-in kinds
  account identifier   an identifier of the account at the model provider that is not the placeholder
  local path           a home path, a temporary path of the system, or the path of the repository of this machine
  user name            the name of the home folder of this machine as a word of its own
  e-mail address       anything of the form name@domain.tld
  key or token         the patterns of scripts/ext/fb6_package.py

Further kinds come from the file given by --terms, which is kept outside the repository. Each line holds a name
of the kind, a tab, and a regular expression. Lines that start with # are skipped. A match is counted without
regard to case.

Every text file of the package is read. Binary files are listed by their suffix and are not read. The script
writes one row per file and kind with the number of matches and the first match, cut to 60 characters. For a
key or token only the length of the match is written. It prints the number of files and matches per kind. The exit
code is 1 if an account identifier, a local path, the user name, or a key or token outside the task files and
the stored programs is found. In a raw reply, an account identifier, a local path or the user name also gives
exit code 1, since raw replies are distributed unchanged. A key pattern in a raw reply is listed and does not
change the exit code, since a model can write a made-up key.

It was written after the results of the study were known.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_package import PROTECTED, RAW, SECRETS, is_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
STRICT = ("account identifier", "local path", "user name", "key or token")


def kinds(terms: Path | None) -> list[tuple[str, re.Pattern]]:
    home = Path.home()
    users = "/" + "Users" + "/"
    out = [("account identifier", re.compile(r"org_(?!REMOVED)[A-Za-z0-9]{12,}|['\"]user_id['\"]\s*:\s*['\"](?!org_REMOVED)[^'\"]+")),
           ("local path", re.compile("|".join([re.escape(str(ROOT)), re.escape(str(ROOT.resolve())), re.escape(str(home)), users + r"(?!<user>)[A-Za-z0-9._\-]+",
                                               r"/(?:private/)?var/folders/\S+", r"/(?:private/)?tmp/[A-Za-z0-9_.\-]*-\d+/\S+"]))),
           ("e-mail address", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}"))]
    if len(home.name) >= 4:
        out.append(("user name", re.compile(r"(?<![A-Za-z0-9])" + re.escape(home.name) + r"(?![A-Za-z0-9])")))
    if terms:
        for line in terms.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                name, rx = line.split("\t", 1)
                out.append((name.strip(), re.compile(rx.strip(), re.I)))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--package", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path, help="CSV file for the matches, outside the package")
    ap.add_argument("--terms", type=Path, help="file with further kinds: name, tab, regular expression")
    a = ap.parse_args()
    pkg = a.package.resolve()
    rules = kinds(a.terms)
    rows, binary = [], Counter()
    per_kind = defaultdict(lambda: [0, 0])
    strict_hit = False
    n_text = 0
    for p in sorted(pkg.rglob("*")):
        if not p.is_file() or ".venv" in p.relative_to(pkg).parts:
            continue
        rel = p.relative_to(pkg).as_posix()
        data = p.read_bytes()
        if not is_text(rel, data):
            binary[p.suffix.lower() or "(no suffix)"] += 1
            continue
        n_text += 1
        text = data.decode("utf-8")
        guarded = bool(PROTECTED.search(rel))
        raw = bool(RAW.search(rel))
        where = "raw reply" if raw else "task file or stored program" if guarded else ""
        for name, rx in rules:
            hits = [m.group(0) for m in rx.finditer(text)]
            if hits:
                rows.append([rel, name, len(hits), hits[0][:60].replace("\n", " "), where])
                per_kind[name][0] += 1
                per_kind[name][1] += len(hits)
                strict_hit |= name in STRICT and (not guarded or raw)
        for name, rx in SECRETS:
            hits = [m.group(0) for m in rx.finditer(text)]
            if hits:
                rows.append([rel, "key or token", len(hits), f"{name}, {len(hits[0])} characters", where])
                per_kind["key or token"][0] += 1
                per_kind["key or token"][1] += len(hits)
                strict_hit |= not guarded
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "kind", "matches", "first_match", "where"])
        w.writerows(rows)
    print(f"text files read: {n_text:,}; binary files not read: {sum(binary.values()):,} ({', '.join(f'{k} {v}' for k, v in sorted(binary.items()))})")
    for name in [n for n, _r in rules] + ["key or token"]:
        print(f"{name:<28} files {per_kind[name][0]:>7,}   matches {per_kind[name][1]:>9,}")
    return 1 if strict_hit else 0


if __name__ == "__main__":
    sys.exit(main())
