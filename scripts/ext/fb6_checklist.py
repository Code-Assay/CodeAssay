#!/usr/bin/env python3
"""One page that follows the items of the numerical check one by one, with the file that shows each and what was found.

Items: denominators, rules for missing values, sampling weights, confidence levels, multiplicity corrections,
ranks, rounding, the same value in several parts of the text, figures, seeds, and the scope of the audit.
Every number on the page is read from an output file or counted here. The script also writes

  value_places.csv    every audited value that is printed at more than one place: its source, the places,
                      the parts of the text they lie in (abstract, introduction, methods, results,
                      discussion, threats, conclusion of the article, and methods, results, threats and
                      appendix of the supplement), the printed forms, and whether every place agrees with the
                      source. Two places belong to the same value if their claims share a first or a second
                      source.
  audit_scope.csv     every section of the article and every part of the supplement with its numeric tokens
                      (digits and number words, counted as the audit counts them) and the number of them
                      that the claims file covers

The text is the article and, with --supplement, its online supplement. A claim is searched as the audit
searches it: in the region of its scope in the article, then in the whole article, then in the same way in
the supplement. The parts of the supplement are read from its headings (`\\section*{S5.1 ...}`).

and it computes the three weighted shares of the sample of failing public tests a second time, from the rows
of the per-test file alone.

Reads   the LaTeX source of the article and of the supplement; reports/r3_fb5/audit_claims.csv,
        audit_result.csv, audit_families.csv and the files named there; reports/r3_fb6/denominators.csv,
        missing_values.csv, seeds.csv, rounding_summary.csv, figure_check_summary.csv, tables_and_figures.csv,
        pubfail_inclusion_tests.csv, pubfail_numbers.csv, pubfail_checks.csv
Writes  reports/r3_fb6/CHECKLIST.md, value_places.csv, audit_scope.csv

The exit code is 1 if the second computation of the shares differs from the stored estimate. The page was
specified after the results of the study were known.

    .venv/bin/python scripts/ext/fb6_checklist.py --manuscript <article> [--supplement <supplement>]        (about 10 seconds)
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
from fb5_audit import Manuscript, check_families, locate, tokens  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FB5, FB6 = ROOT / "reports" / "r3_fb5", ROOT / "reports" / "r3_fb6"
# regions of the article, in order: (label of the region, part of the article, name)
REGIONS = [("abstract", "abstract", "Abstract"), ("sec:intro", "introduction", "Introduction"), ("sec:background", "background", "Background and related work"),
           ("sec:benchmark", "methods", "The extended benchmark (Section 3)"), ("sec:rqs", "methods", "Research questions"), ("sec:models", "methods", "Models"),
           ("sec:protocol", "methods", "Prompts and generation protocol"), ("sec:grading", "methods", "Grading"), ("sec:runs", "methods", "Record of the runs"),
           ("sec:analysis", "methods", "Analysis"), ("sec:deviations", "methods", "Deviations from the plan, checks, reporting"),
           ("sec:results", "results", "Results"), ("sec:discussion", "discussion", "Discussion"), ("sec:threats", "threats", "Threats to validity"),
           ("sec:conclusion", "conclusion", "Conclusion")]
# parts of the supplement: the heading `S<number of the section of the article>.<k>` or `S<letter>` gives the part
SUPPLEMENT_PARTS = {"3": "methods", "4": "methods", "5": "results", "6": "discussion", "7": "threats", "8": "conclusion"}
ORDER = ["abstract", "introduction", "background", "methods", "results", "discussion", "threats", "conclusion", "other"]
ORDER += ["supplement, " + p for p in ("methods", "results", "discussion", "threats", "conclusion", "appendix", "other")]
HOLM_SECTIONS = {"sec:rq11": "RQ1.1", "sec:rq12": "RQ1.2", "sec:rq2": "RQ2", "sec:rq31": "RQ3.1", "sec:rq32": "RQ3.2", "sec:rq41": "RQ4.1", "sec:rq42": "RQ4.2"}


def read(path: Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def supplement_regions(ms: Manuscript) -> list[tuple[str, str, str]]:
    """(label, part, name) of the parts of the supplement that are no part of another part, in their order."""
    parts = {k: v for k, v in ms.regions.items() if k.startswith("part:")}
    top = [k for k, (x, y) in parts.items() if not any(k2 != k and x2 <= x and y <= y2 for k2, (x2, y2) in parts.items())]
    title = {v: k[len("title:"):] for k, v in ms.regions.items() if k.startswith("title:")}
    out = []
    for k in sorted(top, key=lambda k: parts[k][0]):
        m = re.match(r"part:S(\d+|[A-Z])", k)
        part = SUPPLEMENT_PARTS.get(m.group(1), "appendix" if m.group(1).isalpha() else "other") if m else "other"
        out.append((k, "supplement, " + part, "Supplement, " + title.get(parts[k], k)))
    return out


def md(header: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(str(x).replace("|", "/") for x in r) + " |" for r in rows]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manuscript", required=True, type=Path, help="LaTeX source of the article")
    ap.add_argument("--supplement", type=Path, default=None, help="LaTeX source of the online supplement")
    a = ap.parse_args()
    need = [a.manuscript, FB5 / "audit_claims.csv", FB5 / "audit_result.csv", FB5 / "audit_families.csv"] + ([a.supplement] if a.supplement else []) + \
        [FB6 / x for x in ("denominators.csv", "missing_values.csv", "seeds.csv", "rounding_summary.csv", "figure_check_summary.csv", "tables_and_figures.csv",
                           "pubfail_inclusion_tests.csv", "pubfail_numbers.csv", "pubfail_checks.csv")]
    missing = [str(p) for p in need if not p.is_file()]
    if missing:
        raise SystemExit("fb6_checklist.py: input files are missing, nothing was written: " + ", ".join(missing))

    ms = Manuscript(a.manuscript)
    docs = {"article": ms}
    if a.supplement:
        docs["supplement"] = Manuscript(a.supplement)
    two = len(docs) > 1
    claims = read(FB5 / "audit_claims.csv")
    result = {r["claim_id"]: r for r in read(FB5 / "audit_result.csv")}
    if set(result) != {c["claim_id"] for c in claims}:
        raise SystemExit("fb6_checklist.py: audit_result.csv does not hold the claims of audit_claims.csv. Run fb5_audit.py first. Nothing was written.")
    compared = [c for c in claims if c["rule"] != "none"]
    state = Counter(result[c["claim_id"]]["match"] for c in claims)

    # ---- where each claim stands in the text, and the part of the text
    bounds = {"article": [(ms.region(lab), part, lab, name) for lab, part, name in REGIONS if lab in ms.regions]}
    if two:
        bounds["supplement"] = [(docs["supplement"].region(lab), part, lab, name) for lab, part, name in supplement_regions(docs["supplement"])]
    missing_regions = [lab for lab, _p, _n in REGIONS if lab not in ms.regions]
    spans = {}            # claim -> (document, (start, end)), found in the order in which the audit searches
    for c in claims:
        tries = [(name, doc, scope) for name, doc in docs.items() for scope in [c["scope"]] + (["all"] if two and c["locator_type"] == "text" else [])]
        for name, doc, scope in tries:
            try:
                _tok, span = locate(doc, c, scope)
            except (LookupError, KeyError):
                continue
            spans[c["claim_id"]] = (name, span)
            break
    other_place = [cid for cid, (name, _s) in spans.items() if "found_in" in result[cid] and result[cid]["found_in"].split(",")[0] != name]
    if other_place:
        raise SystemExit(f"fb6_checklist.py: {len(other_place)} claims stand in another file here than in audit_result.csv, the first is {other_place[0]}. "
                         "Run fb5_audit.py with the same two files first. Nothing was written.")

    def part_of(place: tuple[str, tuple[int, int]]) -> tuple[str, str]:
        name, (pos, _end) = place
        for (x, y), part, lab, _name in bounds[name]:
            if x <= pos < y:
                return part, lab
        return ("other" if name == "article" else "supplement, other"), ""

    # ---- the same value at several places
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for c in compared:
        s1 = ("S", c["source_file"], c["source_select"], c["source_column"])
        find(s1)
        if c["check_file"]:
            parent[find(("S", c["check_file"], c["check_select"], c["check_column"]))] = find(s1)
    groups = defaultdict(list)
    for c in compared:
        groups[find(("S", c["source_file"], c["source_select"], c["source_column"]))].append(c)
    order = ORDER
    vp, several, several_parts, bad_groups = [], 0, 0, 0
    for _root, cs in groups.items():
        if len(cs) < 2:
            continue
        several += 1
        parts = Counter(part_of(spans[c["claim_id"]])[0] if c["claim_id"] in spans else "not found" for c in cs)
        ok = all(result[c["claim_id"]]["match"] == "yes" for c in cs)
        bad_groups += not ok
        several_parts += len(parts) > 1
        first = cs[0]
        vp.append([first["source_file"], first["source_select"], first["source_column"], result[first["claim_id"]]["source"], len(cs), len(parts),
                   "; ".join(f"{p} {parts[p]}" for p in order + ["not found"] if parts.get(p)), "; ".join(sorted({result[c["claim_id"]]["printed"] for c in cs})),
                   "yes" if ok else "NO", " ".join(c["claim_id"] for c in cs)])
    vp.sort(key=lambda r: (-r[5], -r[4], r[0], r[1]))
    with open(FB6 / "value_places.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["source_file", "source_select", "source_column", "source_value", "places", "parts_of_the_text", "places_by_part", "printed_forms", "all_places_agree", "claims"])
        w.writerows(vp)
    pair_parts = Counter()
    for r in vp:
        ps = [x.rsplit(" ", 1)[0] for x in r[6].split("; ")]
        for p in ps:
            pair_parts[p] += 1

    # ---- scope of the audit: numeric tokens by section and the tokens that the claims file covers
    starts = defaultdict(list)
    for cid, (name, (s, e)) in spans.items():
        starts[(name, s)].append((e, cid))
    scope_rows = []
    for docname, doc in docs.items():
        for (x, y), part, lab, name in bounds[docname]:
            toks = tokens(doc, lab)
            st = Counter()
            for s, e, _w in toks:
                cids = [cid for s2 in range(s - 2, s + 3) for (e2, cid) in starts.get((docname, s2), []) if e2 >= e - 1 or s2 == s]
                if not cids:
                    st["none"] += 1
                elif all(result[c]["match"] == "not a result" for c in cids):
                    st["not a result"] += 1
                else:
                    st["claim"] += 1
            located = [c for c in claims if c["claim_id"] in spans and spans[c["claim_id"]][0] == docname and x <= spans[c["claim_id"]][1][0] < y]
            comp = [c for c in located if c["rule"] != "none"]
            scope_rows.append([docname, lab, name, part, len(toks), st["claim"], st["not a result"], st["none"], len(comp), sum(result[c["claim_id"]]["match"] == "yes" for c in comp)])
    with open(FB6 / "audit_scope.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["document", "region", "name", "part", "numeric_tokens", "tokens_that_are_claims", "tokens_listed_as_no_result", "tokens_not_in_the_claims_file",
                    "values_compared_with_a_source", "of_them_agree"])
        w.writerows(scope_rows)

    # ---- sampling weights, second computation from the per-test file
    tests = read(FB6 / "pubfail_inclusion_tests.csv")
    total = sum(float(r["cell_weight"]) for r in tests)
    w_random = sum(float(r["cell_weight"]) for r in tests if r["stratum"] == "random")
    sample = [r for r in tests if r["in_the_sample"] == "1"]
    den = sum(float(r["cell_weight"]) * float(r["weight_1_over_pi"]) for r in sample if r["stratum"] == "random")
    shares = {}
    for cls in "ABC":
        census = sum(float(r["cell_weight"]) for r in sample if r["stratum"] == "certainty" and r["class"] == cls)
        num = sum(float(r["cell_weight"]) * float(r["weight_1_over_pi"]) for r in sample if r["stratum"] == "random" and r["class"] == cls)
        shares[cls] = 100 * (census + w_random * num / den) / total
    numbers = {r["key"]: r for r in read(FB6 / "pubfail_numbers.csv")}
    stored = {cls: float(numbers[f"share_{cls}"]["value_unrounded"]) for cls in "ABC"}
    shares_ok = all(abs(shares[c] - stored[c]) < 0.0015 for c in "ABC")
    pis = [float(r["pi_exact"]) for r in tests if r["stratum"] == "random"]
    pchecks = read(FB6 / "pubfail_checks.csv")

    # ---- other items
    dens = read(FB6 / "denominators.csv")
    mv = read(FB6 / "missing_values.csv")
    seeds = read(FB6 / "seeds.csv")
    rsum = {r["quantity"]: r["value"] for r in read(FB6 / "rounding_summary.csv")}
    figs = read(FB6 / "figure_check_summary.csv")
    link = read(FB6 / "tables_and_figures.csv")
    fams = check_families()
    level_claims = [c for c in claims if c["level"]]
    lv = defaultdict(Counter)
    for c in level_claims:
        note = result[c["claim_id"]]["note"]
        lv[c["level"]]["other level in the source" if "level in the source" in note else "level not stated near the value" if "does not state" in note else "agree"] += 1
    kinds = defaultdict(Counter)
    for c in compared:
        kinds[c["kind"]][result[c["claim_id"]]["match"]] += 1
    holm_sent = Counter()
    holm_table_of = {}           # table that holds the word -> the file it stands in
    for docname, doc in docs.items():
        for m in re.finditer(r"Holm", doc.text):
            _p, lab = part_of((docname, (m.start(), m.end())))
            sub = next((s for s in HOLM_SECTIONS if s in doc.regions and doc.region(s)[0] <= m.start() < doc.region(s)[1]), None)
            tab = next((lab2 for lab2, (x, y) in doc.regions.items() if lab2.startswith("tab:") and x <= m.start() < y), None)
            holm_sent[tab or sub or lab or ("other" if docname == "article" else "supplement, other")] += 1
            if tab:
                holm_table_of[tab] = docname
    fam_by = Counter()
    for f in fams:
        for sec, word in HOLM_SECTIONS.items():
            if re.search(rf"\b{re.escape(word)}\b", f["stated_in"]):
                fam_by[sec] += 1
        for tab in sorted(set(re.findall(r"tab:[a-z0-9_]+", f["stated_in"]))):
            fam_by[tab] += 1
    # tables with a value that the audit compares with a source, from the claims file; the labels come from the link record
    with_cells = {c["scope"] for c in compared if c["locator_type"] == "table"}
    with_values = {c["scope"] for c in compared}
    tables = sorted({r["label"] for r in link if r["label"].startswith("tab:")})
    audited = [x for x in tables if x in with_cells]
    caption_only = [x for x in tables if x in with_values and x not in with_cells]
    not_audited = [x for x in tables if x not in with_values]
    unknown_tables = sorted(x for x in with_cells if x not in tables)
    if unknown_tables:
        raise SystemExit("fb6_checklist.py: the claims file names tables that tables_and_figures.csv does not hold: " + ", ".join(unknown_tables)
                         + ". Run fb6_link_record.py first. Nothing was written.")
    # the link record gives the same three groups in its column how_checked
    words = {r["label"]: r["how_checked"] for r in link}
    group = {x: "numerical audit" if x in with_cells else "caption, numerical audit" if x in with_values else "" for x in tables}
    differ = sorted(x for x in tables if ("numerical audit" if words[x].startswith("numerical audit") else
                                          "caption, numerical audit" if words[x].startswith("caption, numerical audit") else "") != group[x])
    if differ:
        raise SystemExit("fb6_checklist.py: tables_and_figures.csv and the claims file differ on whether the audit compares values of " + ", ".join(differ)
                         + ". Run fb6_link_record.py first. Nothing was written.")

    # ---- places named in the record of the missing values: every label must be a label of the text
    places_named, not_printed, unknown = Counter(), 0, []
    for r in mv:
        cell = r.get("printed_in_the_final_text", "")
        if cell.startswith("not printed"):
            not_printed += 1
            cell = cell[len("not printed"):].strip()
            cell = cell[len("(rule:"):-1].strip() if cell.startswith("(rule:") and cell.endswith(")") else cell
        for item in [x.strip() for x in cell.split("; ") if x.strip()]:
            item = re.sub(r" \([^()]*\)$", "", item)
            docname = "supplement" if item.startswith("supplement, ") else "article"
            label = item[len("supplement, "):] if docname == "supplement" else item
            label = "part:" + label[len("part "):] if label.startswith("part ") else label
            places_named[docname] += 1
            if docname not in docs or label not in docs[docname].regions:
                unknown.append(f"{item} ({r['case'][:40]})")
    if unknown and two:
        raise SystemExit("fb6_checklist.py: missing_values.csv names places that are no labels of the text: " + "; ".join(unknown[:8]) + ". Nothing was written.")

    n_den = sum(c["kind"] == "denominator" for c in compared)
    text_name = "article and the supplement" if two else "article"
    by_doc = Counter(name for name, _span in spans.values())
    out_seeds = [s for s in seeds if s["record"] == "output value" and s["value_or_seed"]]
    L = ["# Check of the numbers, item by item", "",
         "This page is written by `scripts/ext/fb6_checklist.py`. It follows the items of the numerical check and names, for each, the file and the columns "
         "that show it and what was found. All files are below `reports/r3_fb6/` unless a folder is given. The checked source is "
         f"`{a.manuscript.name}`" + (f", with the online supplement `{a.supplement.name}`" if two else "") + ". The page and the checks behind it were specified "
         "after the results of the study were known.", "",
         "## Result of the comparison", "",
         f"`reports/r3_fb5/audit_result.csv` (columns `printed`, `source`, `source_as_printed`, `match`): {len(claims):,} numbers of the {text_name} are listed, "
         f"{len(compared):,} are compared with a value in an output file, and {state.get('yes', 0):,} agree. "
         f"Not equal: {state.get('NO', 0)}. Not found in the source: {state.get('not found', 0)}. Without a source: {state.get('no source', 0)}. "
         f"Source not readable: {state.get('source error', 0)}. Listed as numbers that are no results: {state.get('not a result', 0)}.", "",
         "## 1. Denominators", "",
         f"- `denominators.csv` (columns `denominator`, `definition`, `count`, `counted_from`, `audit_source`, `agree`): {len(dens)} denominators, each counted "
         f"from the task-level tables. {sum(d['agree'] == 'yes' for d in dens)} have a source in the audit and equal it, {sum(d['agree'] == 'NO' for d in dens)} differ, "
         f"{sum(d['agree'] == '' for d in dens)} are not printed as a denominator of their own.",
         f"- `reports/r3_fb5/audit_result.csv`, rows of the kind `denominator`: {n_den} places where a denominator is printed, "
         f"{kinds['denominator'].get('yes', 0)} agree.", "",
         "## 2. Rules for missing and undefined values", "",
         f"- `MISSING_VALUES.md` and `missing_values.csv` (columns `case`, `statistic`, `rule`, `count`, `counted_from`, `script_and_line`): {len(mv)} rules in "
         f"{len({r['group'] for r in mv})} groups. Every count is made by `fb6_records.py` from the tables named in the row.",
         "- The script checks the identities listed at the end of `MISSING_VALUES.md` (cells, programs, states of each tool) and stops if one fails. All hold.",
         f"- The column `printed_in_the_final_text` says where the final text prints each count. It is kept by hand. It names {places_named.get('article', 0)} places of the "
         f"article and {places_named.get('supplement', 0)} places of the supplement"
         + (", and every one of them is a label of the two sources" if two else "") + f". {not_printed} rows are marked `not printed`.",
         "- `reports/r3_fb5/tool_status.csv` gives the state of each tool for every cell, also for the cells without a program.", "",
         "## 3. Sampling weights", "",
         f"- `pubfail_inclusion_tests.csv` (columns `stratum`, `cell_weight`, `pi_exact`, `weight_1_over_pi`, `in_the_sample`, `class`): one row for each of the "
         f"{len(tests)} failing public tests. The chance of selection of a test of the random stratum lies between {min(pis):.6f} and {max(pis):.6f}.",
         f"- Second computation, made by this script from these rows alone: shares of the three classes {shares['A']:.3f}, {shares['B']:.3f} and {shares['C']:.3f} percent. "
         f"Stored estimate (`pubfail_numbers.csv`, keys `share_A`, `share_B`, `share_C`): {stored['A']:.3f}, {stored['B']:.3f} and {stored['C']:.3f}. "
         f"{'They agree.' if shares_ok else 'THEY DIFFER.'}",
         f"- `pubfail_checks.csv`: {len(pchecks)} checks of the script of the estimate, {sum(r['met'] == 'yes' for r in pchecks)} met.",
         "- Other samples of the article. The 100 surviving mutants were drawn by category, and their estimate is a weighted sum over the categories "
         "(`reports/r3_fb3/mutation_sample_strata.csv`, columns `frame_N`, `weight`, `sampled_n`, `share`; `reports/r3_fb3/mutation.md`, section 3.2). The serial "
         "second grading takes every program of a combination with mixed outcomes and a random sample of the others, and its counts are reported per block "
         "(`reports/r3_fb3/regrade_idle.md`). The checks of 40 items are subsamples for a second reading. These samples are outside the numerical audit, and "
         "this record did not examine their weights further.", "",
         "## 4. Confidence levels", "",
         f"- `reports/r3_fb5/audit_claims.csv`, column `level`, against the level in the source file: {len(level_claims)} interval limits."]
    L += md(["Level (%)", "Interval limits", "Agree", "Source has another level", "Level not stated near the value"],
            [[k, sum(c.values()), c.get("agree", 0), c.get("other level in the source", 0), c.get("level not stated near the value", 0)] for k, c in sorted(lv.items())])
    L += ["", "- The audit takes the level from the name of the source column or from the level column of the source row, which the analysis script writes from its variable.", "",
          "## 5. Multiplicity corrections", "",
          f"- `reports/r3_fb5/audit_families.csv` (columns `family`, `size`, `file`, `p_column`, `holm_column`): {len(fams)} families. The audit counts the members of "
          f"each family in its file and computes the adjusted values again. Families that agree: {sum(f['ok'] == 'yes' for f in fams)}. Families that differ: "
          f"{sum(f['ok'] != 'yes' for f in fams)}.",
          "- Places of the source that hold the word Holm, by section or table, beside the number of families that the list states for that place:"]
    L += md(["Section or table", "Places with the word", "Families stated for it"],
            [[f"`{k}`", v, fam_by.get(k, "")] for k, v in sorted(holm_sent.items())])
    # a table of the supplement restates families of the Results, like the parts of the supplement
    no_family = [k for k in sorted(holm_sent) if (k in HOLM_SECTIONS or holm_table_of.get(k) == "article") and not fam_by.get(k)]
    L += ["", "- The list of families is kept by hand. The places in Section 4, in the threats, in other sections and in the supplement restate a family of the Results. "
          + ("Places inside the Results for which the list holds no family: " + ", ".join(f"`{k}`" for k in no_family) + ". The values printed there are compared "
             "with their output file like other values, and their family is not computed again. " if no_family else "")
          + "A list of the tests that are reported without a correction was not made.", "",
          "## 6. Ranks", "",
          f"- `reports/r3_fb5/audit_result.csv`, rows of the kind `rank`: {sum(kinds['rank'].values())} printed ranks and rank limits, {kinds['rank'].get('yes', 0)} agree.",
          "- Ranks are computed on whole pass counts. `MISSING_VALUES.md`, group \"Tied ranks\", gives the rule for ties per statistic with the number of ties.", "",
          "## 7. Rounding", "",
          "- One rule: a value is computed unrounded and rounded once, in decimal arithmetic, with halves rounded away from zero. A difference is taken before "
          "rounding (`scripts/ext/fb6_rounding.py`, used by the audit and by the table code).",
          f"- `rounding_summary.csv` and `rounding_check.csv`: {rsum.get('audited values with a rounding rule and a match', '')} audited values have a rounding rule. "
          f"{rsum.get('of them: exact value is a tie at the printed precision', '')} are exact ties at the printed precision, and all of them are printed as the rule "
          f"gives. Printed values that the rule does not reproduce: {rsum.get('printed values that the rule does not reproduce', '')}.", "",
          f"## 8. The same value in several parts of the {text_name}", "",
          f"- `value_places.csv` (columns `source_file`, `source_select`, `source_column`, `places`, `places_by_part`, `printed_forms`, `all_places_agree`): "
          f"{several:,} values are printed at more than one place, {several_parts:,} of them in more than one part of the {text_name}. "
          f"Values with a place that does not agree with the source: {bad_groups}.",
          "- Values printed in each part and at one or more other places:"]
    L += md(["Part", "Values"], [[p, pair_parts[p]] for p in order if pair_parts.get(p)])
    L += ["", "- Two places are taken as the same value if their claims share a first or a second source. A restated value that the claims file ties to another "
          "source file is compared with that file and is not grouped here.", "",
          "## 9. Figures", "",
          f"- `figdata_<name>.csv` (columns `series`, `item`, `quantity`, `value`): the plotted values of the {len({r['figure'] for r in figs})} figures that show data, "
          "written by the figure code. `TABLES_AND_FIGURES.md` gives the number of each figure.",
          "- `figure_check.csv` and `figure_check_summary.csv`, written by `fb6_figure_check.py`:"]
    L += md(["Figure", "Plotted values", "Compared with", "Comparisons", "Equal", "Not equal"],
            [[f"`{r['figure']}`", r["plotted_values"], r["kind_of_comparison"], r["comparisons"], r["equal"], r["not_equal"]] for r in figs])
    L += ["", "- Two plotted values are read from a file that stores them with two decimals and a last digit of 5. The table prints the rounded unrounded value. "
          "The difference is below 0.005 points (`figure_check.csv`, column `note`).",
          "- The image files are written again by the analysis chain and compared by checksum (`chain_outputs.csv`).", "",
          "## 10. Seeds and numbers of draws", "",
          f"- `seeds.csv`: {sum(s['record'] == 'constant' for s in seeds)} constants and {sum(s['record'] == 'generator' for s in seeds)} lines that create a random "
          f"number generator, read from the code, and {len(out_seeds)} values of output files with their seed, number of draws and level. "
          f"Seeds of output values that are not found in the code: {sum(s['seed_found_in_code'] == 'not found' for s in out_seeds)}.",
          "- Where a share of draws is printed, its Monte Carlo standard error is stored beside it (`reports/r3_fb5/correctness_c1_first_place_ties.csv`, "
          "`pubfail_intervals.csv`).", "",
          "## 11. Scope of the comparison", "",
          "`audit_scope.csv` counts the numeric tokens of each section of the article" + (" and of each part of the supplement" if two else "")
          + " as the audit counts them (digits and number words, without model names, labels and table headers) and the tokens that the claims file covers."]
    L += md(["Section or part", "Numeric tokens", "Claims", "Listed as no result", "Not in the claims file", "Values compared", "Agree"],
            [[f"{r[2]} (`{r[1]}`)"] + r[4:] for r in scope_rows])
    no_claim = [f"{r[2]} (`{r[1]}`)" for r in scope_rows if r[4] and not r[5] and not r[6]]
    L += ["",
          f"- Claims found in the text: {sum(by_doc.values()):,} of {len(claims):,}"
          + (f", {by_doc.get('article', 0):,} in the article and {by_doc.get('supplement', 0):,} in the supplement." if two else "."),
          f"- Tables with cells that the audit compares with a source: {len(audited)} of {len(tables)}: " + (", ".join(f"`{x}`" for x in audited) or "none") + ".",
          "- Tables of which the audit compares values of the caption only: " + (", ".join(f"`{x}`" for x in caption_only) or "none") + ".",
          "- Tables without a compared value: " + (", ".join(f"`{x}`" for x in not_audited) or "none") + ". `TABLES_AND_FIGURES.md` names the source file of each table "
          "and gives the same three groups in its line Checked.",
          "- Sections and parts with numeric tokens of which the claims file covers none: " + (", ".join(no_claim) or "none") + ".",
          "- The audit compares a printed value with a value in an output file. That the output files follow from the task-level tables is shown by the rerun of "
          "the analysis chain (`CHAIN.md`, `chain_outputs.csv`, `ACCEPTANCE_TEST.md`).",
          "- The claims file was written by the authors together with the comparison. A second reading of a sample of claims against the PDF by a person who did "
          "not write them is not part of this record."]
    if missing_regions:
        L += ["- Regions that the source does not hold under the expected label: " + ", ".join(f"`{x}`" for x in missing_regions) + "."]
    L += ["", "## 12. Values that could not be reproduced", "",
          ("None. Every compared value agrees with its source." if state.get("yes", 0) == len(compared) else
           f"{len(compared) - state.get('yes', 0)} compared values do not agree with their source in this source file. They are listed in `reports/r3_fb5/AUDIT.md`."), ""]
    (FB6 / "CHECKLIST.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote CHECKLIST.md, value_places.csv ({len(vp)} values at more than one place) and audit_scope.csv ({len(scope_rows)} regions); "
          f"second computation of the weighted shares: {'equal' if shares_ok else 'NOT EQUAL'}")
    return 0 if shares_ok else 1


if __name__ == "__main__":
    sys.exit(main())
