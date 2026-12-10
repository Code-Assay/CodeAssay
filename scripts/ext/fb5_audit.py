#!/usr/bin/env python3
"""Numerical audit of the manuscript against machine-readable outputs.

The script reads a LaTeX source, finds every claim listed in reports/r3_fb5/audit_claims.csv by its
locator, parses the printed value, reads the source value from a CSV file, applies the stated rule
and compares. It imports no analysis script, only the rounding rule of scripts/ext/fb6_rounding.py. It only
reads CSV files and the manuscript, and with --supplement a second LaTeX file.

Article and supplement
  The article can have an online supplement in a second LaTeX file (--supplement). A claim is then
  searched in the article first, in the region that its `scope` names, and for a text claim after that in
  the whole article. If it is not found there, it is searched in the supplement in the same way. The
  column `found_in` of the result file says where the claim was found: `article`, `article, other place`,
  `supplement` or `supplement, other place`. `other place` means that the piece of text was found once in
  the whole file, outside the region that the scope names or without such a region. Without --supplement
  only the region of the scope is searched, and the outputs have the columns they had before.
  A piece of text that stands in both files is found in the article. A claim for the supplement
  therefore needs a piece that does not occur exactly once in the article.
  A part of the supplement that is headed `\\section*{S5.1 ...}` or `\\subsection*{SF.1 ...}` has the
  scope `part:S5.1` or `part:SF.1`.

Locators
  text   `scope` names a region of the manuscript: a label of a section, of a table or of a figure,
         or `abstract`. `locator` is a short piece of the sentence in plain form (see `plain`), in
         which each printed value stands in double square brackets. `hole` is the index of the value
         that the claim refers to. The piece must occur once in the region. The other values in
         brackets may change, the words around them may not.
  table  `scope` is the label of the table, `locator` is `row key|column index`, `hole` is the index
         of the number in the cell. The row key is the first cell of the row. Where rows are grouped
         it is `group/first cell`, and where the first cell is empty it is `first cell above/second
         cell`.

Sources
  `source_file` is a CSV file below the repository root. `source_select` is a list of conditions on
  columns, joined by `;` (`=`, `!=`, `<`, `>`, `<=`, `>=`, and `^=` for a cell that starts with the text; a `;` that is
  followed by a space belongs to a value). `source_column` is a column, optionally
  with `#k` for the k-th number in the cell (counted from 0), or one of `count()`, `min(col)`, `max(col)`, `sum(col)`,
  `mean(col)`, `median(col)` over the selected rows. A second source (`check_*`) is compared in the
  same way where it is given.

Rules
  int         the source is a whole number and equals the printed one
  round(n)    the source is rounded once, half away from zero, to n decimals
  p(n)        as round(n); a printed `< x` holds if the source is below x
  none        the number is not a result (definition, design choice, part of a name); no source
  Prefixes, applied to the source before rounding and joined by `|`: `x100`, `x0.01`, `neg`, `abs`.

Rounding rule of the audit: values are computed unrounded, rounded once, half away from zero, to
the printed precision. Differences are taken before rounding. The audit reports every value for
which rounding half to even would print another digit, and every source that is itself stored
rounded with a last digit of 5 one place below the printed precision.

Coverage
  The script lists every numeric token (digits and number words) of the Results of the article
  (--coverage-scope, default `sec:results`) and says whether a claim covers it. With --supplement the
  same count is made for the result parts of the supplement (--supplement-coverage, default the parts
  S5.1 to S5.4 and SF). With --coverage-all the count is made for the abstract and for every section
  of the first level of the manuscript, and for every part of the supplement, in place of these
  regions. A token that no claim covers does not change the exit code. It is listed in
  audit_tokens.csv and in AUDIT.md.

Reads   the manuscript given by --manuscript, the supplement given by --supplement (optional),
        reports/r3_fb5/audit_claims.csv, reports/r3_fb5/audit_families.csv and the source files named there.
Writes  reports/r3_fb5/audit_result.csv, audit_tokens.csv, AUDIT.md. No timestamp is written. With
        --supplement the result file has the column `found_in`, and with --supplement or
        --coverage-all the token file has the columns `file` and `region`.

Run from the repository root (a few seconds):

    .venv/bin/python scripts/ext/fb5_audit.py --manuscript path/to/manuscript.tex
    .venv/bin/python scripts/ext/fb5_audit.py --manuscript path/to/article.tex --supplement path/to/supplement.tex

The exit code is 1 if a claim fails, cannot be found, or has no source, or if a general check fails.
"""
from __future__ import annotations

import argparse
import csv
import re
import statistics
import sys
from collections import Counter, OrderedDict, defaultdict
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fb6_rounding import round_half_away  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "r3_fb5"
CLAIMS = OUT / "audit_claims.csv"
FAMILIES = OUT / "audit_families.csv"

WORDS = {"no": 0, "none": 0, "neither": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
         "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
         "twenty": 20, "twenty-nine": 29, "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
         "sixth": 6, "twelfth": 12, "fourteenth": 14, "half": 0.5}
NUM = r"[-+]?\d[\d,]*(?:\.\d+)?"
HOLE = r"(<\s*" + NUM + r"|" + NUM + r"|[A-Za-z][A-Za-z-]*)"
SECTIONING = {"section": 1, "subsection": 2, "subsubsection": 3}
# heading of a part of a supplement, for example `S5.1 RQ1: ...`, `SF Sensitivity ...` or `SF.1 Grading ...`
PART = re.compile(r"(S(?:\d+|[A-Z])(?:\.\d+)*)\s")
SUPPLEMENT_COVERAGE = "part:S5.1,part:S5.2,part:S5.3,part:S5.4,part:SF"


# ---------------------------------------------------------------- manuscript

def strip_comments(tex: str) -> str:
    out = []
    for line in tex.split("\n"):
        if line.lstrip().startswith("%"):
            continue
        out.append(re.sub(r"(?<!\\)%.*$", "", line))
    return "\n".join(out)


def unwrap(tex: str, macro: str) -> str:
    """Remove `\\macro{` and its closing brace, keep the content."""
    key = "\\" + macro + "{"
    while True:
        i = tex.find(key)
        if i < 0:
            return tex
        depth, j = 1, i + len(key)
        while j < len(tex) and depth:
            c = tex[j]
            if c == "\\":
                j += 2
                continue
            depth += (c == "{") - (c == "}")
            j += 1
        tex = tex[:i] + tex[i + len(key):j - 1] + tex[j:]


def plain(tex: str) -> str:
    """Plain form used by the locators: no math signs, `%` for `\\%`, single spaces."""
    t = tex.replace("\\%", "%").replace("$", "").replace("~", " ").replace("\\,", "").replace("{,}", ",")
    t = t.replace("``", '"').replace("''", '"')
    return re.sub(r"\s+", " ", t)


class Manuscript:
    def __init__(self, path: Path) -> None:
        raw = path.read_text(encoding="utf-8")
        self.text = plain(unwrap(strip_comments(raw), "rev"))
        self.regions: dict[str, tuple[int, int]] = {"all": (0, len(self.text))}
        self.top: list[str] = []  # the abstract and the sections of the first level, in the order of the text
        t = self.text
        heads = [(m.start(), SECTIONING[m.group(1)]) for m in
                 re.finditer(r"\\(section|subsection|subsubsection)\*?\{", t)]
        end_doc = len(t)
        for k, (pos, level) in enumerate(heads):
            end = next((p for p, lv in heads[k + 1:] if lv <= level), end_doc)
            m = re.compile(r"\\label\{([^}]*)\}").search(t, pos, min(end, pos + 400))
            name = re.match(r"\\(?:section|subsection|subsubsection)\*?\{([^}]*)\}", t[pos:pos + 300])
            part = PART.match(name.group(1)) if name else None
            if m:
                self.regions[m.group(1)] = (pos, end)
            if name:
                self.regions.setdefault("title:" + name.group(1), (pos, end))
                if part:
                    self.regions.setdefault("part:" + part.group(1), (pos, end))
            if level == 1 and (m or name):
                self.top.append("part:" + part.group(1) if part else (m.group(1) if m else "title:" + name.group(1)))
        for m in re.finditer(r"\\begin\{(table\*?|figure\*?|apptable)\}", t):
            e = t.find("\\end{" + m.group(1) + "}", m.start())
            lab = re.search(r"\\label\{([^}]*)\}", t[m.start():e])
            if lab:
                self.regions[lab.group(1)] = (m.start(), e)
        a = t.find("\\abstract{")
        if a >= 0:
            self.regions["abstract"] = (a, t.find("\\keywords", a))
            self.top.insert(0, "abstract")
        self.tables: dict[str, dict[str, list[list[str]]]] = {}

    def region(self, scope: str) -> tuple[int, int]:
        if scope not in self.regions:
            raise KeyError(f"scope {scope} not found in the manuscript")
        return self.regions[scope]

    def find_text(self, scope: str, locator: str) -> re.Match:
        a, b = self.region(scope)
        parts = re.split(r"\[\[.*?\]\]", locator)
        rx = HOLE.join(re.escape(p) for p in parts)
        hits = list(re.finditer(rx, self.text[a:b]))
        if len(hits) != 1:
            raise LookupError(f"locator occurs {len(hits)} times in {scope}")
        return hits[0]

    def table(self, label: str) -> dict[str, list[list[str]]]:
        if label in self.tables:
            return self.tables[label]
        a, b = self.region(label)
        t = self.text[a:b]
        s = t.find("\\begin{tabular}")
        e = t.find("\\end{tabular}")
        body = t[t.find("\\toprule", s):e]
        rows: dict[str, list[list[str]]] = defaultdict(list)
        group, above = "", ""
        offset = a + t.find("\\toprule", s)
        pos = 0
        for chunk in body.split("\\\\"):
            start = offset + pos
            pos += len(chunk) + 2
            if "&" not in chunk and "\\multicolumn" not in chunk:
                continue
            cells, spans, p = [], [], 0
            for raw in chunk.split("&"):
                cells.append(clean_cell(raw))
                spans.append((start + p, start + p + len(raw)))
                p += len(raw) + 1
            if len(cells) == 1 or (cells[0] and not any(cells[1:]) and "\\multicolumn" in chunk):
                group = cells[0]
                continue
            first = cells[0]
            keys = []
            if first:
                above = first
                keys += [first, group + "/" + first]
                if len(cells) > 1 and cells[1]:
                    keys.append(first + "/" + cells[1])
            elif len(cells) > 1:
                keys.append(above + "/" + cells[1])
            for k in keys:
                rows[k].append([cells, spans, chunk])
        self.tables[label] = rows
        return rows

    def find_cell(self, label: str, locator: str, hole: int) -> tuple[str, tuple[int, int]]:
        key, col = locator.rsplit("|", 1)
        rows = self.table(label)
        if key not in rows or len(rows[key]) != 1:
            raise LookupError(f"row key occurs {len(rows.get(key, []))} times in {label}")
        cells, spans, chunk = rows[key][0]
        col = int(col)
        if col >= len(cells):
            raise LookupError("no such column")
        raw = self.text[spans[col][0]:spans[col][1]]
        nums = list(re.finditer(NUM, strip_tex(raw)))
        if hole >= len(nums):
            raise LookupError(f"cell holds {len(nums)} numbers")
        # position of the number in the manuscript text, for the coverage count
        raw_nums = list(re.finditer(NUM, mask_tex(raw)))
        span = (spans[col][0] + raw_nums[hole].start(), spans[col][0] + raw_nums[hole].end())
        return nums[hole].group(0), span


def mask_tex(raw: str) -> str:
    """Blank out commands and their arguments that are not printed, keeping the length."""
    def blank(m: re.Match) -> str:
        return " " * len(m.group(0))
    t = re.sub(r"\\multicolumn\{\d+\}\{[^}]*\}", blank, raw)
    t = re.sub(r"\\cmidrule(\([a-z]*\))?\{[^}]*\}", blank, t)
    t = re.sub(r"\\[A-Za-z]+", blank, t)
    return t


def strip_tex(raw: str) -> str:
    return mask_tex(raw)


def clean_cell(raw: str) -> str:
    t = re.sub(r"\\multicolumn\{\d+\}\{[^}]*\}", "", raw)
    t = re.sub(r"\\cmidrule(\([a-z]*\))?\{[^}]*\}", "", t)
    t = re.sub(r"\\(midrule|toprule|bottomrule|addlinespace|textit|centering)", "", t)
    t = t.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- values

def parse_printed(tok: str) -> tuple[Decimal, int, bool]:
    """Value, number of decimals, and whether the token has the form `< x`."""
    t = tok.strip()
    less = t.startswith("<")
    t = t.lstrip("<").strip().replace(",", "").replace("+", "")
    low = t.lower()
    if low in WORDS:
        return Decimal(str(WORDS[low])), 0, less
    d = Decimal(t)
    return d, max(0, -d.as_tuple().exponent), less


def rnd(x: Decimal, n: int, mode=ROUND_HALF_UP) -> Decimal:
    """x at n decimals. The default is the one rule of scripts/ext/fb6_rounding.py, halves away from zero."""
    if mode == ROUND_HALF_UP:
        return round_half_away(x, n)
    return x.quantize(Decimal(1).scaleb(-n), rounding=mode)


_CSV: dict[str, tuple[list[str], list[dict[str, str]]]] = {}


def read_csv(rel: str) -> tuple[list[str], list[dict[str, str]]]:
    if rel not in _CSV:
        with (ROOT / rel).open(newline="", encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            _CSV[rel] = (list(rd.fieldnames or []), list(rd))
    return _CSV[rel]


def to_dec(s: str) -> Decimal:
    return Decimal(s.strip())


def conditions(select: str) -> list[str]:
    """Conditions of a selection. A `;` that is followed by a space belongs to a value."""
    return [c for c in re.split(r";(?! )", select) if c]


def cond(row: dict[str, str], c: str) -> bool:
    m = re.match(r"^(.*?)(\^=|<=|>=|!=|=|<|>)(.*)$", c)
    if not m:
        raise ValueError(f"cannot read the condition {c}")
    col, op, val = m.group(1), m.group(2), m.group(3)
    if col not in row:
        raise KeyError(f"no column {col}")
    cell = row[col]
    if op == "=":
        return cell == val
    if op == "!=":
        return cell != val
    if op == "^=":
        return cell.startswith(val)
    try:
        a, b = to_dec(cell), to_dec(val)
    except InvalidOperation:
        return False
    return {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]


def source_value(rel: str, select: str, column: str) -> tuple[Decimal, str, dict[str, str]]:
    """Value, its text in the file, and the first selected row."""
    _, rows = read_csv(rel)
    sel = [r for r in rows if all(cond(r, c) for c in conditions(select))]
    agg = re.match(r"^(count|min|max|sum|mean|median)\((.*)\)$", column)
    if agg:
        f, col = agg.group(1), agg.group(2)
        if f == "count":
            return Decimal(len(sel)), str(len(sel)), (sel[0] if sel else {})
        vals = [to_dec(r[col]) for r in sel if r[col].strip() != ""]
        if not vals:
            raise LookupError("no rows selected")
        v = {"min": min, "max": max, "sum": sum, "mean": lambda x: sum(x) / Decimal(len(x)),
             "median": statistics.median}[f](vals)
        return Decimal(v), str(v), sel[0]
    if len(sel) != 1:
        raise LookupError(f"{len(sel)} rows selected in {rel} by {select}")
    k = None
    if "#" in column:
        column, k = column.rsplit("#", 1)
    if column not in sel[0]:
        raise KeyError(f"no column {column} in {rel}")
    cell = sel[0][column]
    if k is not None:
        cell = re.findall(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", cell)[int(k)]
    return to_dec(cell), cell, sel[0]


def compare(printed: Decimal, nd: int, less: bool, src: Decimal, src_text: str, rule: str) -> tuple[bool, str, str]:
    """Match, the source value as it would print, and a note."""
    steps = rule.split("|")
    core = steps[-1]
    for s in steps[:-1]:
        if s == "x100":
            src = src * 100
        elif s == "x0.01":
            src = src / 100
        elif s == "neg":
            src = -src
        elif s == "abs":
            src = abs(src)
        else:
            raise ValueError(f"unknown prefix {s}")
    note = []
    if core == "int":
        ok = src == src.to_integral_value() and src == printed
        return ok, (str(int(src)) if src == src.to_integral_value() else format(src, "f")), ""
    m = re.match(r"^(round|p)\((\d+)\)$", core)
    if not m:
        raise ValueError(f"unknown rule {core}")
    n = int(m.group(2))
    if less:
        ok = src < printed
        return ok, format(src, "f"), "printed as an upper limit"
    if nd != n:
        note.append(f"printed with {nd} decimals, rule says {n}")
    up, even = rnd(src, n), rnd(src, n, ROUND_HALF_EVEN)
    if up != even:
        note.append(f"tie: half to even would print {even}")
    digits = src_text.strip().lstrip("+-")
    if "e" not in digits.lower() and "." in digits and len(digits.split(".")[1]) == n + 1 and digits.endswith("5") \
            and len(steps) == 1:
        note.append("source is stored rounded and ends in 5 one place below the printed precision")
    return up == rnd(printed, n) and nd == n, str(up), "; ".join(note)


# ---------------------------------------------------------------- general checks

def holm(ps: list[float]) -> list[float]:
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    out, run = [0.0] * m, 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, ps[i] * (m - r)))
        out[i] = run
    return out


def check_families() -> list[dict[str, str]]:
    res = []
    if not FAMILIES.exists():
        return res
    with FAMILIES.open(newline="", encoding="utf-8") as fh:
        fams = list(csv.DictReader(fh))
    for f in fams:
        _, rows = read_csv(f["file"])
        sel = [r for r in rows if all(cond(r, c) for c in conditions(f["select"]))]
        raw = [float(r[f["p_column"]]) for r in sel]
        stored = [float(r[f["holm_column"]]) for r in sel]
        mine = holm(raw)
        worst = max((abs(a - b) for a, b in zip(mine, stored)), default=0.0)
        tol = float(f["tolerance"])
        ok = len(sel) == int(f["size"]) and worst <= tol
        res.append({"family": f["family"], "size_stated": f["size"], "size_in_file": str(len(sel)),
                    "file": f["file"], "p_column": f["p_column"], "holm_column": f["holm_column"],
                    "largest_difference_to_recomputed_holm": f"{worst:.2g}", "tolerance": f["tolerance"],
                    "stated_in": f["stated_in"], "ok": "yes" if ok else "NO"})
    return res


# tables in which one column is the difference of two others: label, minuend, subtrahend, difference
DIFF_COLUMNS = [("tab:correctness", 6, 2, 7), ("tab:extract", 3, 2, 4)]


def printed_differences(docs: list[tuple[str, Manuscript]]) -> list[dict[str, str]]:
    """Cells whose printed difference is not the difference of the two printed values of the row."""
    out = []
    for label, a, b, d in DIFF_COLUMNS:
        ms = next((x for _, x in docs if label in x.regions), None)
        if ms is None:
            continue
        seen = set()
        for key, hits in ms.table(label).items():
            for cells, _, chunk in hits:
                if id(cells) in seen or len(cells) <= max(a, b, d):
                    continue
                seen.add(id(cells))
                try:
                    va, vb = (Decimal(re.findall(NUM, cells[k])[0].replace("+", "")) for k in (a, b))
                    vd = Decimal(re.findall(NUM, cells[d])[0].replace("+", ""))
                except (IndexError, InvalidOperation):
                    continue
                if va - vb != vd:
                    out.append({"table": label, "row": cells[0] or key, "values": f"{va} and {vb}", "printed": str(vd),
                                "of_printed": str(va - vb)})
    return out


def source_level(column: str, row: dict[str, str]) -> str:
    m = re.search(r"ci_?(\d\d)", column)
    if m:
        return m.group(1)
    for k in ("level", "level_pct"):
        if row.get(k, "").strip():
            return row[k].strip()
    return ""


# ---------------------------------------------------------------- coverage

# names that hold digits; they are removed before the numeric tokens are counted
NAMES = ["Qwen3.5 397B", "DeepSeek V4 Pro", "gpt-oss-120b", "DeepSeek V4 Flash", "Qwen3 Coder 480B",
         "Mistral Large 2512", "Llama 4 Maverick", "Gemma 4 31B", "Qwen3.6 35B", "Qwen3 Coder Next",
         "gpt-oss-20b", "Nemotron 3.5 Lightning", "Llama 3.3 70B", "Mistral Small 3.2", "Ministral 14B",
         "Gemma 3 12B", "Ling 3.0 Tiny", "Llama 3.1 8B", "Gemma 3 4B", "GPT-5.6-sol", "Claude Sonnet 5",
         "Claude Sonnet 4.5", "Claude Haiku 4.5", "Gemini 2.5 Flash", "GPT-4o mini", "GPT-4o", "DeepSeek V4",
         "Python 3", "s^2_w", "2^{19}", "task102", "W293", "B608", "B110", "RQ1.1", "RQ1.2", "RQ3.1",
         "RQ3.2", "RQ4.1", "RQ4.2", "RQ1", "RQ2", "RQ3", "RQ4"]
STRIP = [r"\\(?:ref|label|cite[a-z]*|includegraphics(?:\[[^\]]*\])?|begin|end|cmidrule(?:\([a-z]*\))?|setlength)\{[^}]*\}(?:\{[^}]*\})?",
         r"\\multicolumn\{\d+\}\{[^}]*\}", r"\\[A-Za-z]+(?:\[[^\]]*\])?"]


def tokens(ms: Manuscript, scope: str) -> list[tuple[int, int, str]]:
    """Numeric tokens of a region: digits, and number words outside tables. Table headers are left out."""
    a, b = ms.region(scope)
    t = ms.text[a:b]

    def blank(m: re.Match) -> str:
        return " " * len(m.group(0))
    # number words inside a tabular are labels, and the header row of a table holds no values
    tabs = [(m.start(), t.find("\\end{tabular}", m.start())) for m in re.finditer(r"\\begin\{tabular\}", t)]
    for x, _ in tabs:
        y = t.find("\\midrule", x)
        t = t[:x] + " " * (y - x) + t[y:]
    for rx in STRIP:
        t = re.sub(rx, blank, t)
    for name in NAMES:
        t = t.replace(name, " " * len(name))
    out = [(a + m.start(), a + m.end(), m.group(0)) for m in re.finditer(r"(?<![A-Za-z\d.])" + NUM, t)]
    out = [(s, e - 1, w[:-1]) if w.endswith(",") else (s, e, w) for s, e, w in out]
    words = [w for w in WORDS if w not in ("no", "none", "neither", "first", "second", "third", "half")]
    for m in re.finditer(r"(?<![A-Za-z-])(" + "|".join(sorted(words, key=len, reverse=True)) + r")(?![A-Za-z-])", t, flags=re.I):
        if not any(x <= m.start() < y for x, y in tabs):
            out.append((a + m.start(), a + m.end(), m.group(0)))
    return sorted(out)


# ---------------------------------------------------------------- main

def locate(ms: Manuscript, c: dict[str, str], scope: str) -> tuple[str, tuple[int, int]]:
    """Printed token of a claim in one region of one file, and its position in the text of the file."""
    if c["locator_type"] == "table":
        return ms.find_cell(scope, c["locator"], int(c["hole"]))
    m = ms.find_text(scope, c["locator"])
    g = int(c["hole"]) + 1
    a0 = ms.region(scope)[0]
    return m.group(g), (a0 + m.start(g), a0 + m.end(g))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manuscript", required=True, type=Path, help="LaTeX source of the manuscript")
    ap.add_argument("--supplement", type=Path, default=None,
                    help="LaTeX source of the online supplement; a claim that is not found in the manuscript is searched there")
    ap.add_argument("--coverage-scope", default="sec:results", help="region of the manuscript for the token count")
    ap.add_argument("--supplement-coverage", default=SUPPLEMENT_COVERAGE,
                    help="regions of the supplement for the token count, joined by commas (default: the parts S5.1 to S5.4 and SF)")
    ap.add_argument("--coverage-all", action="store_true",
                    help="count the tokens of the abstract and of every section of the manuscript, and of every part of the supplement")
    ap.add_argument("--claims", type=Path, default=CLAIMS, help="claims file (default: reports/r3_fb5/audit_claims.csv)")
    ap.add_argument("--out-dir", type=Path, default=OUT, help="directory for the outputs (default: reports/r3_fb5)")
    args = ap.parse_args()
    ms = Manuscript(args.manuscript)
    two = args.supplement is not None
    docs = [("article", ms)] + ([("supplement", Manuscript(args.supplement))] if two else [])
    with args.claims.open(newline="", encoding="utf-8") as fh:
        claims = list(csv.DictReader(fh))

    results, spans = [], {}
    for c in claims:
        r = OrderedDict(claim_id=c["claim_id"], section=c["section"], scope=c["scope"], kind=c["kind"],
                        printed_in_claims=c["printed"], printed="", source="", source_as_printed="",
                        check_source="", match="", note="")
        if two:
            r["found_in"] = ""
            r.move_to_end("found_in", last=False)
            for k in ("scope", "section", "claim_id"):
                r.move_to_end(k, last=False)
        notes = []
        # places to search: the region of the scope, and with a supplement also the whole text of each file
        tries = []
        for name, doc in docs:
            tries.append((name, doc, c["scope"]))
            if two and c["locator_type"] == "text":
                tries.append((name + ", other place", doc, "all"))
        tok, span, where, errors = "", None, None, []
        for name, doc, scope in tries:
            try:
                tok, span = locate(doc, c, scope)
                where = (name, doc, scope)
                break
            except (LookupError, KeyError) as e:
                errors.append(f"{name}: {e}" if two else str(e))
        if where is None:
            r["match"] = "not found"
            r["note"] = "; ".join(errors)
            results.append(r)
            continue
        found_in, doc, found_scope = where
        spans[c["claim_id"]] = (found_in.split(",")[0], span)
        r["printed"] = tok
        if two:
            r["found_in"] = found_in
        if tok.replace(" ", "") != c["printed"].replace(" ", ""):
            notes.append(f"the claims file records {c['printed']}")
        if c["rule"] == "none":
            r["match"] = "not a result"
            r["note"] = "; ".join([c["note"]] + notes)
            results.append(r)
            continue
        if not c["source_file"]:
            r["match"] = "no source"
            r["note"] = "; ".join([c["note"]] + notes)
            results.append(r)
            continue
        try:
            pv, nd, less = parse_printed(tok)
            sv, st, row = source_value(c["source_file"], c["source_select"], c["source_column"])
            ok, shown, n1 = compare(pv, nd, less, sv, st, c["rule"])
            r["source"], r["source_as_printed"] = st, shown
            if c.get("check_file"):
                cv, ct, _ = source_value(c["check_file"], c["check_select"], c["check_column"])
                ok2, shown2, n2 = compare(pv, nd, less, cv, ct, c["rule"])
                r["check_source"] = ct
                if not ok2:
                    notes.append(f"second source gives {shown2}")
                if "stored rounded" in n1:
                    # the first source cannot settle the digit; the second source, which is more precise, does
                    ok = ok2
                    notes.append("first source is stored rounded with a last digit of 5; settled by the second source")
                    if n2:
                        notes.append(n2)
                else:
                    ok = ok and ok2
                    if n1:
                        notes.append(n1)
            elif n1:
                notes.append(n1)
            if c.get("level"):
                lv = source_level(c["source_column"], row)
                if lv and lv != c["level"]:
                    notes.append(f"level in the source is {lv}, the claims file says {c['level']}")
                    ok = False
                a0, b0 = doc.region(found_scope)
                window = doc.text[a0:b0] if c["locator_type"] == "table" else doc.text[max(a0, span[0] - 400):span[1]]
                if c["level"] + "%" not in window:
                    notes.append(f"the text near the value does not state {c['level']}%")
            r["match"] = "yes" if ok else "NO"
        except (LookupError, ValueError, ArithmeticError) as e:
            r["match"] = "source error"
            notes.append(f"{type(e).__name__}: {e}")
        r["note"] = "; ".join(notes)
        results.append(r)

    with (args.out_dir / "audit_result.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(results[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(results)

    # coverage of the numeric tokens of the Results, and with a supplement of its result parts
    regions = [("article", ms, args.coverage_scope)]
    if two:
        regions += [("supplement", docs[1][1], x.strip()) for x in args.supplement_coverage.split(",") if x.strip()]
    if args.coverage_all:
        regions = [(name, doc, scope) for name, doc in docs for scope in doc.top]
    by_start = defaultdict(list)
    for cid, (name, (s, e)) in spans.items():
        by_start[(name, s)].append((e, cid))
    kind_of = {r["claim_id"]: r["match"] for r in results}
    tok_rows = []
    for name, doc, scope in regions:
        for s, e, w in tokens(doc, scope):
            cids = [cid for s2 in range(s - 2, s + 3) for (e2, cid) in by_start.get((name, s2), []) if e2 >= e - 1 or s2 == s]
            state = "not in the claims file"
            if cids:
                state = "not a result" if all(kind_of[c] == "not a result" for c in cids) else "claim"
            ctx = doc.text[max(0, s - 50):e + 30]
            row = {"position": s, "token": w, "state": state, "claim_ids": " ".join(cids), "context": ctx}
            if two or args.coverage_all:
                row = {"file": name, "region": scope, **row}
            tok_rows.append(row)
    with (args.out_dir / "audit_tokens.csv").open("w", newline="", encoding="utf-8") as fh:
        head = ["position", "token", "state", "claim_ids", "context"]
        w = csv.DictWriter(fh, fieldnames=(["file", "region"] if two or args.coverage_all else []) + head, lineterminator="\n")
        w.writeheader()
        w.writerows(tok_rows)

    fams = check_families()
    diffs = printed_differences(docs)
    write_report(args, claims, results, tok_rows, fams, diffs)
    bad = [r for r in results if r["match"] in ("NO", "not found", "no source", "source error")]
    bad_f = [f for f in fams if f["ok"] != "yes"]
    print(f"{len(results)} claims: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r['match'] for r in results).items())))
    if two:
        print("found in: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(r['found_in'] or 'nowhere' for r in results).items())))
    for name, _, scope in regions:
        many = two or args.coverage_all
        part = [t for t in tok_rows if not many or (t["file"], t["region"]) == (name, scope)]
        label = f"{scope} of the {name}" if many else scope
        print(f"tokens in {label}: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(t['state'] for t in part).items())))
    print(f"Holm families checked: {len(fams)}, failed: {len(bad_f)}")
    return 1 if bad or bad_f else 0


def md_table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(x).replace("|", "/") for x in r) + " |" for r in rows]
    return out


def write_report(args, claims, results, tok_rows, fams, diffs) -> None:
    by_id = {c["claim_id"]: c for c in claims}
    states = ["yes", "NO", "not found", "no source", "source error", "not a result"]
    two = args.supplement is not None
    files = f"Manuscript file: `{args.manuscript.name}`. "
    if two:
        files += f"Supplement file: `{args.supplement.name}`. "
    L = ["# Numerical audit of the manuscript", "",
         files + "Claims file: `reports/r3_fb5/audit_claims.csv`. "
         "Single results: `reports/r3_fb5/audit_result.csv`.", "",
         "Rounding rule: values are computed unrounded and rounded once, half away from zero, to the printed "
         "precision. Differences are taken before rounding.", ""]
    total = Counter(r["match"] for r in results)
    L += ["## Result", ""]
    L += md_table(["Claims"] + states, [[len(results)] + [total.get(s, 0) for s in states]])
    if two:
        L += ["", "## Counts by place", "",
              "A claim is searched in the article first and then in the supplement. `other place` means that the "
              "piece of text was found once in the whole file and not in the region that the scope of the claim names.", ""]
        place = defaultdict(Counter)
        for r in results:
            place[r["found_in"] or "not found"][r["match"]] += 1
        L += md_table(["Found in", "Claims"] + states,
                      [[s, sum(c.values())] + [c.get(x, 0) for x in states] for s, c in sorted(place.items())])
    L += ["", "## Counts by section", ""]
    sec = defaultdict(Counter)
    for r in results:
        sec[r["section"]][r["match"]] += 1
    L += md_table(["Section", "Claims"] + states, [[s, sum(c.values())] + [c.get(x, 0) for x in states] for s, c in sec.items()])
    L += ["", "## Counts by table", ""]
    tab = defaultdict(Counter)
    for r in results:
        if by_id[r["claim_id"]]["locator_type"] == "table":
            tab[r["scope"]][r["match"]] += 1
    L += md_table(["Table", "Cells"] + states, [[s, sum(c.values())] + [c.get(x, 0) for x in states] for s, c in tab.items()])
    L += ["", "## Counts by kind of value", ""]
    kind = defaultdict(Counter)
    for r in results:
        kind[r["kind"]][r["match"]] += 1
    L += md_table(["Kind", "Claims"] + states, [[s, sum(c.values())] + [c.get(x, 0) for x in states] for s, c in sorted(kind.items())])

    def listing(title: str, state: str) -> None:
        rows = [r for r in results if r["match"] == state]
        L.extend(["", f"## {title} ({len(rows)})", ""])
        if not rows:
            L.append("None.")
            return
        L.extend(md_table(["Claim", "Section", "Locator", "Printed", "Source", "Source as printed", "Note"],
                          [[r["claim_id"], r["section"], by_id[r["claim_id"]]["scope"] + ": " + by_id[r["claim_id"]]["locator"],
                            r["printed"], r["source"], r["source_as_printed"], r["note"]] for r in rows]))
    listing("Mismatches", "NO")
    listing("Claims that were not found in the manuscript", "not found")
    listing("Claims without a source", "no source")
    listing("Claims whose source could not be read", "source error")

    L += ["", "## Coverage", ""]
    if two or args.coverage_all:
        groups = OrderedDict()
        for t in tok_rows:
            groups.setdefault((t["file"], t["region"]), []).append(t)
        L += ["An extraction of every numeric token (digits and number words) is made for "
              + ("the abstract and every section of the article and for every part of the supplement. " if args.coverage_all else
                 "the Results of the article and for the result parts of the supplement. ")
              + "Model names, labels and the header rows of tables are left "
              "out. A token is a claim, or it is listed in the claims file as a number that is not a result, or it is "
              "not in the claims file (`audit_tokens.csv`).", ""]
        L += md_table(["File", "Region", "Tokens", "Claims", "Not a result", "Not in the claims file"],
                      [[f, sc, len(ts)] + [sum(t["state"] == x for t in ts) for x in ("claim", "not a result", "not in the claims file")]
                       for (f, sc), ts in groups.items()])
        L += [""]
    else:
        tc = Counter(t["state"] for t in tok_rows)
        L += [f"An extraction of every numeric token (digits and number words) from the region `{args.coverage_scope}` "
              f"finds {len(tok_rows)} tokens. Model names, labels and the header rows of tables are left out. "
              f"Of these tokens, {tc.get('claim', 0)} are claims, "
              f"{tc.get('not a result', 0)} are listed in the claims file as numbers that are not results, and "
              f"{tc.get('not in the claims file', 0)} are not in the claims file (`audit_tokens.csv`).", ""]
    nr = Counter(by_id[r["claim_id"]]["note"] for r in results if r["match"] == "not a result")
    if nr:
        L += ["Numbers that are not results, by reason:", ""]
        L += md_table(["Reason", "Tokens"], [[k, v] for k, v in sorted(nr.items(), key=lambda x: (-x[1], x[0]))])
    left = [t for t in tok_rows if t["state"] == "not in the claims file"]
    if left and (two or args.coverage_all):
        L += ["", "Tokens that are not in the claims file:", ""]
        L += md_table(["File", "Region", "Token", "Context"], [[t["file"], t["region"], t["token"], t["context"]] for t in left])
    elif left:
        L += ["", "Tokens that are not in the claims file:", ""]
        L += md_table(["Token", "Context"], [[t["token"], t["context"]] for t in left])

    L += ["", "## Rounding", ""]
    ties = [r for r in results if "tie:" in r["note"]]
    amb = [r for r in results if "source is stored rounded and ends" in r["note"]]
    settled = [r for r in results if "settled by the second source" in r["note"]]
    dec = [r for r in results if "decimals, rule says" in r["note"]]
    L += [f"Values for which rounding half to even would print another digit: {len(ties)}.", ""]
    if ties:
        L += md_table(["Claim", "Printed", "Source", "Note"], [[r["claim_id"], r["printed"], r["source"], r["note"]] for r in ties])
    L += ["", f"Values whose source is stored rounded and ends in 5 one place below the printed precision, so that "
          f"the source cannot settle the printed digit: {len(amb)}.", ""]
    if amb:
        L += md_table(["Claim", "Printed", "Source", "Second source"], [[r["claim_id"], r["printed"], r["source"], r["check_source"]] for r in amb])
    L += ["", f"Values whose first source is stored rounded with a last digit of 5 and which the unrounded second "
          f"source settles: {len(settled)}.", ""]
    if settled:
        L += md_table(["Claim", "Printed", "First source", "Second source", "Match"],
                      [[r["claim_id"], r["printed"], r["source"], r["check_source"], r["match"]] for r in settled])
    L += ["", f"Values printed with another number of decimals than the rule states: {len(dec)}.", ""]
    if dec:
        L += md_table(["Claim", "Printed", "Note"], [[r["claim_id"], r["printed"], r["note"]] for r in dec])

    L += ["", "Differences are computed before rounding. The cells below differ from the difference of the two "
          "printed values beside them, which a reader may compute. They agree with their source.", ""]
    L += md_table(["Table", "Row", "Printed values", "Printed difference", "Difference of the printed values"],
                  [[d["table"], d["row"], d["values"], d["printed"], d["of_printed"]] for d in diffs] or [["none", "", "", "", ""]])
    L += ["", "## Denominators", ""]
    den = [r for r in results if r["kind"] == "denominator"]
    dc = defaultdict(Counter)
    for r in den:
        c = by_id[r["claim_id"]]
        dc[(c["note"] or c["source_file"].rsplit("/", 1)[-1] + ": " + c["source_select"] + " " + c["source_column"],
            r["source_as_printed"])][r["match"]] += 1
    L += md_table(["Denominator", "Value in the data", "Places checked", "Match", "Other"],
                  [[k[0], k[1], sum(c.values()), c.get("yes", 0), sum(c.values()) - c.get("yes", 0)] for k, c in sorted(dc.items())])

    L += ["", "## Confidence levels", ""]
    lv = [r for r in results if by_id[r["claim_id"]].get("level")]
    lc = defaultdict(Counter)
    for r in lv:
        lc[by_id[r["claim_id"]]["level"]]["bad" if "level in the source" in r["note"] else
                                           ("unstated" if "does not state" in r["note"] else "ok")] += 1
    L += ["For each interval bound the claims file records the level of the source. The audit compares it with the "
          "level in the name of the source column or in the level column of the source row, and it requires that "
          "the text within 400 characters before the value, or the caption of the table, states this level.", ""]
    L += md_table(["Level (%)", "Interval bounds", "Agree", "Source has another level", "Level not stated near the value"],
                  [[k, sum(c.values()), c.get("ok", 0), c.get("bad", 0), c.get("unstated", 0)] for k, c in sorted(lc.items())])
    un = [r for r in lv if "does not state" in r["note"]]
    if un:
        L += ["", "Interval bounds whose level is not stated within 400 characters before the value:", ""]
        L += md_table(["Claim", "Section", "Printed", "Level of the source", "Locator"],
                      [[r["claim_id"], r["section"], r["printed"], by_id[r["claim_id"]]["level"], by_id[r["claim_id"]]["locator"]] for r in un])

    L += ["", "## Holm families", ""]
    if fams:
        L += ["Each family is read from its file. The audit counts its members and recomputes the Holm-adjusted "
              "values from the unadjusted ones.", ""]
        L += md_table(["Family", "Size stated", "Size in file", "File", "Largest difference", "Stated in", "Agrees"],
                      [[f["family"], f["size_stated"], f["size_in_file"], f["file"], f["largest_difference_to_recomputed_holm"], f["stated_in"], f["ok"]] for f in fams])
    (args.out_dir / "AUDIT.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
