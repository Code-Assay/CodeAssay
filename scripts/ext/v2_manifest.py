#!/usr/bin/env python3
"""Write tasks/manifest_v2.json and tasks/categories_v2.json for v2 tasks.

Same schema as the v1 files. Category comes from audit/v2/spec_register.csv.
v1 files are never modified. A combined view is produced by readers, not here.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import (TASKS, V2_CATEGORIES, V2_MANIFEST, CATEGORIES,  # noqa: E402
                           read_register, sha256_file, v2_ids)


def main() -> None:
    reg = read_register()
    man, cats, missing = {}, {}, []
    for t in v2_ids():
        d = TASKS / t
        man[t] = {rel: sha256_file(d / rel) for rel in ("task.yaml", "src/solution.py", "tests/test_solution.py")}
        c = reg.get(t, {}).get("category")
        if c not in CATEGORIES:
            missing.append(t)
        cats[t] = c
    json.dump(man, open(V2_MANIFEST, "w"), indent=1)
    json.dump(cats, open(V2_CATEGORIES, "w"), indent=1)
    print(f"manifest_v2: {len(man)} tasks; categories_v2: {len(cats)}; missing category: {missing}")
    if missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
