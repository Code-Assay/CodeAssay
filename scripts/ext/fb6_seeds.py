#!/usr/bin/env python3
"""One record of every seed and every number of draws of the analysis scripts.

The record is read from the code and from the output files, so that it cannot differ from them.

  constant        a module-level constant of a script whose name marks a seed, an offset of a seed, or a
                  number of draws, permutations, subsets or simulated repetitions, with its value
  generator       every line of a script that creates a random number generator (NumPy `default_rng`, or
                  `random.Random` and `random.seed` of the Python standard library), with the function it
                  stands in, the seed as written, and the value of the seed where it follows from constants and
                  whole numbers alone. Where the seed holds a loop index, the expression is given with the
                  constants replaced by their values.
  seed expression every place where a seed is formed outside a generator line: an argument named like a seed
                  in a call, or a local variable named like a seed. Many generators take their seed from such
                  an argument. The fixed part of the expression is given, which is its value with every
                  loop index set to zero.
  output value    every row of an output file that has a column for a seed or a number of draws, with the
                  seed, the draws and the level that the script wrote from its variables. The last column says
                  where this seed is found in the code: as the value of a generator line or of a seed
                  expression, or as a base constant or the fixed part of a seed expression plus an offset below
                  1,000. The script that writes the output file is searched first.

A stream of random numbers is reproducible only for a given version of the library. The versions are pinned
in requirements-r3.txt. Several seeds look like dates. They are kept as they are, since a printed digit of a
resampled value can depend on the seed.

Reads   the scripts listed in SCRIPTS, and the CSV files below reports/r3, r3_fb3, r3_fb5, r3_fb6 and r3_fb7 that hold a
        column `seed`, `draws`, or a column whose name starts with `seed_` or `draws_`
Writes  reports/r3_fb6/seeds.csv

It was specified after the results of the study were known.
It computes no result.

    .venv/bin/python scripts/ext/fb6_seeds.py        (about 2 seconds)
"""
from __future__ import annotations

import argparse
import ast
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXT = ROOT / "scripts" / "ext"
OUT = ROOT / "reports" / "r3_fb6" / "seeds.csv"
# steps of the chain (scripts/ext/fb6_run_chain.py) with the modules they import, then the steps outside the chain
CHAIN = ["r3_stats.py", "r3_stats_extra.py", "r3_stats_quality.py", "xb_stats.py", "r3_sens_extract.py", "fb3_stats.py", "fb3_stats_common.py",
         "fb3_stats_c19.py", "fb3_stats_c20.py", "fb3_stats_c21.py", "fb3_stats_c22.py", "fb3_protocol.py", "fb3_protocol_load.py",
         "fb3_pubfail.py", "fb3_pubfail_common.py", "fb3_regrade_idle_report.py", "fb3_reqmap_report.py", "fb4_numbers.py", "fb5_tools.py",
         "fb5_quality.py", "fb5_correctness.py", "fb5_pubfail_estimate.py", "fb6_pubfail_design.py", "fb5_prompts.py", "fb5_stability.py",
         "fb5_instrument.py", "fb5_budget.py", "fb5_validation.py", "fb6_table3.py", "fb7_common.py", "fb7_transitions.py", "fb7_matched_count.py",
         "fb7_extraction_rule.py", "fb7_artifact_inventory.py", "item_variance.py", "hp_stats.py", "fb5_audit_sources.py", "fb6_audit_tables.py",
         "audit_sources_hplus.py", "audit_sources_text.py", "audit_sources_r5.py",
         "fb5_audit.py", "fb6_rounding_check.py", "fb6_figure_check.py", "fb6_records.py", "fb6_link_record.py", "fb6_checklist.py", "make_tables.py", "make_figures.py",
         "fb8_list_check.py", "fb8_independent.py"]
OUTSIDE = ["fb3_regrade_idle.py", "fb3_mutation.py", "fb3_reqmap.py", "fb3_reading_c8.py", "fb5_excerpt_rerun.py", "v2_kappa.py",
           "hp_container_grade.py", "hp_rules_exec.py", "hp_lists.py", "hp_mutants.py", "hp_second_rater_sample.py"]
NAME = re.compile(r"(SEED|^OFF_|^OFFSETS$|^NB\d*$|^NB_|^NBOOT$|^N_BOOT$|^NSUB$|^NPERM$|^N_SIM$|^N_LIT$|^N_LONG$|^N_S1_RUNS$|^N_RANDOM$|DRAWS|^M_[A-Z]+$|^R4_NSUB$|^LEGACY_)")
GENERATORS = {"default_rng": "numpy.random.default_rng", "Random": "random.Random", "seed": "random.seed"}
REPORTS = ("r3", "r3_fb3", "r3_fb5", "r3_fb6", "r3_fb7")


class Unknown(Exception):
    pass


def value_of(node: ast.AST, consts: dict) -> object:
    """Value of an expression made of whole numbers, known constants, tuples, dicts and + - *."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, str)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name) and node.id in consts:
        return consts[node.id]
    if isinstance(node, ast.Attribute) and node.attr in consts:        # a constant imported as module.NAME
        return consts[node.attr]
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
        a, b = value_of(node.left, consts), value_of(node.right, consts)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a + b if isinstance(node.op, ast.Add) else a - b if isinstance(node.op, ast.Sub) else a * b
    if isinstance(node, ast.Tuple):
        return tuple(value_of(e, consts) for e in node.elts)
    if isinstance(node, ast.Dict):
        return {value_of(k, consts): value_of(v, consts) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Subscript):
        base, key = value_of(node.value, consts), value_of(node.slice, consts)
        if isinstance(base, (dict, tuple)):
            try:
                return base[key]
            except (KeyError, IndexError, TypeError) as e:
                raise Unknown from e
    raise Unknown


def fixed_part(node: ast.AST, consts: dict):
    """Value of a seed expression with every part that is not known before the run set to zero, or None."""
    try:
        v = value_of(node, consts)
        return v if isinstance(v, int) else None
    except Unknown:
        pass
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
        a, b = fixed_part(node.left, consts), fixed_part(node.right, consts)
        if isinstance(node.op, ast.Mult):
            return 0
        a, b = a or 0, b or 0
        return a + b if isinstance(node.op, ast.Add) else a - b
    return None


def show(node: ast.AST, consts: dict) -> str:
    """The expression as written, with the names of known whole-number constants followed by their value."""
    text = ast.unparse(node)
    for name in sorted({n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(consts.get(n.id), int)}, key=len, reverse=True):
        text = re.sub(rf"\b{name}\b", f"{name}[{consts[name]}]", text)
    return text


def module_constants(tree: ast.Module) -> list[tuple[str, int, ast.AST]]:
    out = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            out.append((node.targets[0].id, node.lineno, node.value))
    return out


def scan(name: str, known: dict) -> tuple[list[list], dict]:
    path = EXT / name
    tree = ast.parse(path.read_text(encoding="utf-8"))
    consts = dict(known)
    rows = []
    for cname, line, value in module_constants(tree):
        try:
            v = value_of(value, consts)
        except Unknown:
            continue
        consts[cname] = v
        if NAME.search(cname) and cname.isupper():
            rows.append(["constant", f"scripts/ext/{name}", line, "", cname, ast.unparse(value), str(v), "", "", "", ""])
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    seed_params: dict[str, list[tuple[int, str]]] = {}        # function -> positions of its parameters named like a seed
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            pos = [(i, x.arg) for i, x in enumerate(node.args.args) if "seed" in x.arg.lower()]
            if pos:
                seed_params[node.name] = pos

    def enclosing(node: ast.AST) -> str:
        p = node
        while p in parents:
            p = parents[p]
            if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return p.name
        return ""

    def expression_row(node: ast.AST, what: str, value: ast.AST) -> None:
        if isinstance(value, ast.Constant) and value.value is None:
            return
        try:
            val = str(value_of(value, consts))
        except Unknown:
            fp = fixed_part(value, consts)
            val = f"set at run time: {show(value, consts)}" + (f"; fixed part {fp}" if fp else "")
        rows.append(["seed expression", f"scripts/ext/{name}", node.lineno, enclosing(node), what, ast.unparse(value), val, "", "", "", ""])

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and "seed" in node.targets[0].id.lower() \
                and enclosing(node):
            expression_row(node, "variable " + node.targets[0].id, node.value)
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg and "seed" in kw.arg.lower():
                    expression_row(node, "argument " + kw.arg, kw.value)
            fn = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ""
            for idx, pname in seed_params.get(fn, []):          # a seed handed over by position
                if idx < len(node.args) and not isinstance(node.args[idx], ast.Starred):
                    expression_row(node, f"argument {pname} of {fn}", node.args[idx])
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        fname = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if fname not in GENERATORS:
            continue
        if fname == "seed" and not (isinstance(f, ast.Attribute) and ast.unparse(f.value) in ("random", "np.random")):
            continue
        if fname == "Random" and isinstance(f, ast.Attribute) and ast.unparse(f.value) != "random":
            continue
        func, p = "", node
        while p in parents:
            p = parents[p]
            if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func = p.name
                break
        if not node.args:
            rows.append(["generator", f"scripts/ext/{name}", node.lineno, func, GENERATORS[fname], "no seed given", "", "", "", "", ""])
            continue
        arg = node.args[0]
        try:
            val = str(value_of(arg, consts))
        except Unknown:
            fp = fixed_part(arg, consts)
            val = "set at run time: " + show(arg, consts) + (f"; fixed part {fp}" if fp else "")
        rows.append(["generator", f"scripts/ext/{name}", node.lineno, func, GENERATORS[fname], ast.unparse(arg), val, "", "", "", ""])
    return rows, {k: v for k, v in consts.items() if k.isupper()}


def output_rows(code_seeds: set[int], bases: list[tuple[int, str, str]], writer: dict[str, str]) -> list[list]:
    rows = []
    for folder in REPORTS:
        for path in sorted((ROOT / "reports" / folder).glob("*.csv")):
            if path == OUT:
                continue
            with open(path, encoding="utf-8", newline="") as f:
                rd = csv.DictReader(f)
                head = rd.fieldnames or []
                pairs = [(c, "draws" + c[4:] if "draws" + c[4:] in head else "draws" if "draws" in head else "") for c in head if c == "seed" or c.startswith("seed_")]
                if not pairs and not any(c == "draws" or c.startswith("draws_") for c in head):
                    continue
                if not pairs:
                    pairs = [("", c) for c in head if c == "draws" or c.startswith("draws_")]
                keycol = next((c for c in ("key", "model", "class", "quantity", "procedure", "comparison", "construct", "measure") if c in head), head[0])
                seen = set()
                for r in rd:
                    for scol, dcol in pairs:
                        seed, draws = (r.get(scol, "") or "").strip(), (r.get(dcol, "") or "").strip() if dcol else ""
                        if not seed and not draws:
                            continue
                        level = (r.get("level") or r.get("level_pct") or "").strip()
                        if not level:
                            m = re.search(r"ci_?(\d\d)", scol + " " + dcol)
                            level = m.group(1) if m else ""
                        ident = " ".join(x for x in (r.get(keycol, ""), r.get("treatment", ""), r.get("prompt", "") if keycol != "prompt" else "",
                                                     r.get("interval", ""), r.get("truth", ""), scol if scol not in ("", "seed") else "") if x)
                        where = ""
                        if seed:
                            try:
                                s = int(float(seed))
                                own = writer.get(str(path.relative_to(ROOT)), "")
                                if s in code_seeds:
                                    where = "value of a generator line or of a seed expression"
                                else:
                                    near = sorted((0 if script in own else 1, s - b, n) for b, n, script in bases if 0 <= s - b < 1000)
                                    where = f"{near[0][2]} plus {near[0][1]}" if near else "not found"
                            except ValueError:
                                where = "text: " + seed[:60]
                        if (ident, seed, draws, level) in seen:
                            continue
                        seen.add((ident, seed, draws, level))
                        rows.append(["output value", str(path.relative_to(ROOT)), "", "", ident, "", seed, draws, level, where, ""])
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.parse_args()
    missing = [n for n in CHAIN + OUTSIDE if not (EXT / n).is_file()]
    if missing:
        raise SystemExit("fb6_seeds.py: scripts are missing, nothing was written: " + ", ".join(missing))
    rows, by_script = [], {}
    # modules whose constants others import
    order = ["fb3_stats_common.py", "fb3_pubfail_common.py", "fb5_correctness.py", "fb5_prompts.py", "fb3_mutation.py", "fb3_reqmap.py", "hp_stats.py"]
    for name in order + [n for n in CHAIN + OUTSIDE if n not in order]:
        tree = ast.parse((EXT / name).read_text(encoding="utf-8"))
        imported = {}
        for node in tree.body:                               # constants imported from another analysis script
            if isinstance(node, ast.ImportFrom) and node.module and node.module + ".py" in by_script:
                for a in node.names:
                    if a.name in by_script[node.module + ".py"]:
                        imported[a.asname or a.name] = by_script[node.module + ".py"][a.name]
            if isinstance(node, ast.ImportFrom) and node.module == "ext":      # `from ext import hp_stats as H`, constants used as H.SEED
                for a in node.names:
                    imported.update(by_script.get(a.name + ".py", {}))
        r, consts = scan(name, imported)
        by_script[name] = consts
        part = "chain" if name in CHAIN else "outside the chain"
        rows += [x[:10] + [part] for x in r]
    code_seeds = {int(x[6]) for x in rows if x[0] in ("generator", "seed expression") and re.fullmatch(r"-?\d+", x[6])}
    bases = []
    for name, consts in by_script.items():
        for k, v in consts.items():
            if "SEED" in k and isinstance(v, int) and not isinstance(v, bool):
                bases.append((v, f"{k} of {name}", name))
    for x in rows:
        m = re.search(r"fixed part (\d+)$", x[6])
        if m:
            bases.append((int(m.group(1)), f"fixed part of line {x[2]} of {Path(x[1]).name}", Path(x[1]).name))
    writer: dict[str, str] = {}
    record = ROOT / "reports" / "r3_fb6" / "chain_outputs.csv"
    if record.is_file():
        sys.path.insert(0, str(EXT))
        from fb6_run_chain import STEPS
        cmd = {n: c for n, c, _needs, _what in STEPS}
        with open(record, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(line for line in f if not line.startswith("#")):
                writer[r["file"]] = writer.get(r["file"], "") + " " + cmd.get(r["step"], "")
    rows.sort(key=lambda x: (CHAIN.index(Path(x[1]).name) if Path(x[1]).name in CHAIN else 99, x[1], int(x[2])))
    outs = output_rows(code_seeds, bases, writer)
    head = ["record", "file", "line", "function", "name_or_generator_or_key", "expression", "value_or_seed", "draws", "level_pct", "seed_found_in_code", "part"]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows + outs)
    n_c, n_g = sum(x[0] == "constant" for x in rows), sum(x[0] == "generator" for x in rows)
    not_found = [x for x in outs if x[9] == "not found"]
    n_e = sum(x[0] == "seed expression" for x in rows)
    print(f"wrote {OUT.relative_to(ROOT)}: {n_c} constants, {n_e} seed expressions and {n_g} generator lines of {len(CHAIN + OUTSIDE)} scripts, "
          f"{len(outs)} output values with a seed or a number of draws; seeds of output values not found in the code: {len(not_found)}")
    for x in not_found[:10]:
        print("  not found:", x[1], x[4], x[6])
    return 0


if __name__ == "__main__":
    sys.exit(main())
