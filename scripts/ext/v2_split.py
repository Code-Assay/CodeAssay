#!/usr/bin/env python3
"""Public/hidden split for v2 tasks only.

Same rule as scripts/make_test_split.py (even index -> hidden, odd -> public,
preamble kept on both sides), applied only to tasks/python/taskNNN with
NNN >= 200. Writes tasks/python/test_split_manifest_v2.json. The v1 files and
manifest are not read or written.
"""
from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from make_test_split import split_source  # noqa: E402
from ext.v2_common import TASKS, V2_SPLIT_MANIFEST, v2_ids  # noqa: E402


def main() -> None:
    only = set(sys.argv[1:])
    manifest = json.load(open(V2_SPLIT_MANIFEST)) if V2_SPLIT_MANIFEST.exists() else {}
    errors = []
    for t in v2_ids():
        if only and t not in only:
            continue
        f = TASKS / t / "tests" / "test_solution.py"
        if not f.exists():
            errors.append((t, "no tests/test_solution.py")); continue
        r = split_source(f.read_text(encoding="utf-8"))
        if len(r["public_names"]) < 2 or len(r["hidden_names"]) < 2:
            errors.append((t, f"fewer than 2 tests per side: {r['public_names']} / {r['hidden_names']}")); continue
        for sub, key in (("tests_public", "public"), ("tests_hidden", "hidden")):
            d = TASKS / t / sub
            d.mkdir(exist_ok=True)
            (d / "test_solution.py").write_text(r[key], encoding="utf-8")
            ast.parse(r[key])
        manifest[t] = {k: r[k] for k in ("n_total", "public_names", "hidden_names", "has_class")}
        manifest[t]["n_public"] = len(r["public_names"])
        manifest[t]["n_hidden"] = len(r["hidden_names"])
        print(f"{t}: total={r['n_total']} public={len(r['public_names'])} hidden={len(r['hidden_names'])}")
    json.dump(dict(sorted(manifest.items(), key=lambda kv: (len(kv[0]), kv[0]))),
              open(V2_SPLIT_MANIFEST, "w"), indent=2)
    if errors:
        print("ERRORS:")
        for t, e in errors:
            print("  ", t, e)
        sys.exit(1)


if __name__ == "__main__":
    main()
