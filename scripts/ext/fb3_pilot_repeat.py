#!/usr/bin/env python3
"""Repeat of the discrimination pilot (PROCESS.md step 7) on the frozen v2 tasks.

The pilot of September 2026 ran three models outside the study panel once over
the 215 drafted v2 tasks. This script runs the same three models once over the
201 tasks of the tag v2-tasks-final, under the settings of that pilot:
scripts/agents/openrouter_agent.py, standard prompt, temperature 0, 16,384
output tokens, one second call on the public tests, 60 second timeout,
PYTHONHASHSEED=0, and the provider exclusion that the old runinfo.json records.

It never runs scripts/ext/v2_pilot.py and it writes only to
  .agent_runs/r3-pilotrep-<slug>/                  (one folder per model)
  reports/r3_fb3/pilot_repeat.md, .json and .csv
It refuses to start when one of these paths resolves into a folder of the old
pilot (.agent_runs/r3-pilot-<slug>/), into reports/v2/ or onto the register.
The register and the old pilot folders are read, never written.

Steps (source .env first for --check, --dry-run and --generate):
  python -B scripts/ext/fb3_pilot_repeat.py --check
  python -B scripts/ext/fb3_pilot_repeat.py --dry-run
  python -B scripts/ext/fb3_pilot_repeat.py --generate --models M --limit 5
  python -B scripts/ext/fb3_pilot_repeat.py --cost
  python -B scripts/ext/fb3_pilot_repeat.py --generate --models M
  python -B scripts/ext/fb3_pilot_repeat.py --grade      (run without the keys)
  python -B scripts/ext/fb3_pilot_repeat.py --report

Generation is safe to start again: a task whose attempt is complete in
events.jsonl is skipped, so no task gets a second repair call. A task whose
first call ended with an API error and no program is run again once at the end
of the run, as the old pilot did (reports/v2/pilot_run3.sh), and the rerun is
logged as a driver_reissue event.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import CATEGORIES, REGISTER, ROOT, TASKS, v2_ids  # noqa: E402

AGENT = ROOT / "scripts" / "agents" / "openrouter_agent.py"
RUNS = ROOT / ".agent_runs"
RUN_PREFIX = "r3-pilotrep-"
OLD_PREFIX = "r3-pilot-"
OUT = ROOT / "reports" / "r3_fb3"
OUT_MD, OUT_JSON, OUT_CSV = OUT / "pilot_repeat.md", OUT / "pilot_repeat.json", OUT / "pilot_repeat.csv"
OLD_REPORTS = ROOT / "reports" / "v2"
OLD_PILOT_JSON = OLD_REPORTS / "pilot.json"
SCRATCH = ROOT / ".verify_scratch"
TAG = "v2-tasks-final"
MARK = "fb3_pilot_repeat.py"

MODELS = ["deepseek/deepseek-chat-v3-0324", "mistralai/mistral-small-2603", "qwen/qwen3-coder-30b-a3b-instruct"]
# provider_ignore as recorded in the runinfo.json of the old run folders
PROVIDER_IGNORE = {"deepseek/deepseek-chat-v3-0324": "", "mistralai/mistral-small-2603": "Novita",
                   "qwen/qwen3-coder-30b-a3b-instruct": "Novita"}
PILOT_ENV = {"OPENROUTER_TEMPERATURE": "0", "OPENROUTER_MAX_OUTPUT_TOKENS": "16384", "PYTHONHASHSEED": "0"}
# every variable that changes what the harness sends or keeps; all are removed, so the harness uses its defaults
HARNESS_KEYS = ["OPENROUTER_OMIT_TEMPERATURE", "OPENROUTER_TOP_P", "OPENROUTER_SEED", "OPENROUTER_PROVIDER_ONLY",
                "OPENROUTER_PROVIDER_ORDER", "OPENROUTER_PROVIDER_IGNORE", "OPENROUTER_QUANTIZATIONS",
                "OPENROUTER_ALLOW_FALLBACKS", "OPENROUTER_REQUIRE_PARAMETERS", "OPENROUTER_REASONING",
                "OPENROUTER_MODEL", "OPENROUTER_EXCERPT_LINES", "OPENROUTER_EXTRACT", "OPENROUTER_SAVE_RAW",
                "OPENROUTER_TIMEOUT_S", "OPENROUTER_TOKEN_BUDGET", "VB_POST_REPAIR_PUBLIC_CHECK", "PYTEST_TIMEOUT_S",
                "RUN_ROOT"]
DEFAULT_TOKEN_BUDGET = 1_500_000      # input plus output tokens per model run (second guard)
DEFAULT_USD_CAP = 10.0                # all three runs together (first guard)
GRADE_FIELDS = ["task", "program_present", "repair_attempted", "attempt1_public_pass", "attempt1_hidden_pass",
                "final_public_pass", "final_hidden_pass", "final_hidden_pass_regrade", "sha256_attempt1",
                "sha256_final"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def slug(model: str) -> str:
    return model.replace("/", "__").replace(":", "_")


def run_root_of(model: str) -> Path:
    return RUNS / f"{RUN_PREFIX}{slug(model)}"


def cache_key(task: str, model: str) -> str:
    return f"{task}__{model.replace('/', '__')}__standard.py"


def is_secret_name(name: str) -> bool:
    u = name.upper()
    if u in ("OPENROUTER_TOKEN_BUDGET", "OPENROUTER_MAX_OUTPUT_TOKENS"):
        return False
    return any(s in u for s in ("API_KEY", "APIKEY", "SECRET", "TOKEN", "PASSWORD", "CREDENTIAL")) or u.endswith("_KEY")


# --------------------------------------------------------------------------
# guards
# --------------------------------------------------------------------------
def guard_paths(models: list[str]) -> None:
    """Stop unless every output path is a new place outside the old pilot."""
    old_dirs = [p.resolve() for p in RUNS.glob(f"{OLD_PREFIX}*")]
    protected = [OLD_REPORTS.resolve(), REGISTER.resolve()]
    targets = [run_root_of(m) for m in models] + [OUT_MD, OUT_JSON, OUT_CSV]
    for p in targets:
        if p.is_symlink():
            sys.exit(f"refusing to start: {p} is a symbolic link")
        rp = p.resolve()
        for part in rp.relative_to(rp.anchor).parts:
            if part.startswith(OLD_PREFIX):
                sys.exit(f"refusing to start: {rp} lies in an old pilot folder ({part})")
        for o in old_dirs + protected:
            if rp == o or o in rp.parents:
                sys.exit(f"refusing to start: {rp} resolves into {o}")
    for m in models:
        rr = run_root_of(m)
        if not rr.name.startswith(RUN_PREFIX) or rr.resolve().parent != RUNS.resolve():
            sys.exit(f"refusing to start: unexpected run folder {rr}")
    for p in (OUT_MD, OUT_JSON, OUT_CSV):
        if p.exists() and MARK not in p.read_text(encoding="utf-8")[:2000]:
            sys.exit(f"refusing to start: {p} exists and was not written by this script")


_GIT: list[str] = []


def git_bin() -> str:
    """A git binary that runs from this interpreter. On macOS the /usr/bin/git shim fails when the
    interpreter is an x86_64 build, so the command line tools binary is tried as well. Read-only use."""
    if not _GIT:
        for g in ("git", "/Library/Developer/CommandLineTools/usr/bin/git", "/opt/homebrew/bin/git", "/usr/local/bin/git"):
            try:
                r = subprocess.run([g, "-C", str(ROOT), "rev-parse", "--git-dir"], capture_output=True, text=True)
            except OSError:
                continue
            if r.returncode == 0:
                _GIT.append(g)
                break
        else:
            sys.exit("no working git binary found; nothing was run")
    return _GIT[0]


def guard_tasks(ids: list[str]) -> str:
    """Stop unless tasks/ is identical to the tag; return the commit of the tag."""
    r = subprocess.run([git_bin(), "-C", str(ROOT), "diff", "--name-only", TAG, "--", "tasks"], capture_output=True, text=True)
    if r.returncode != 0 or r.stdout.strip():
        sys.exit(f"tasks/ differs from the tag {TAG}; nothing was run\n{r.stdout[:2000]}{r.stderr[:2000]}")
    r = subprocess.run([git_bin(), "-C", str(ROOT), "status", "--porcelain", "--", "tasks"], capture_output=True, text=True)
    if r.stdout.strip():
        sys.exit("tasks/ holds untracked or changed files; nothing was run")
    for t in ids:
        if not sorted((TASKS / t / "tests_public").glob("test_*.py")) or not (TASKS / t / "tests_hidden").is_dir():
            sys.exit(f"{t} has no public or hidden tests")
    c = subprocess.run([git_bin(), "-C", str(ROOT), "rev-parse", f"{TAG}^{{commit}}"], capture_output=True, text=True)
    if c.returncode != 0 or len(c.stdout.strip()) != 40:
        sys.exit(f"the tag {TAG} could not be read; nothing was run")
    for t in ids:
        check_frozen(t, ("task.yaml", "tests_public", "tests_hidden", "src"))
    return c.stdout.strip()


_TAG_BLOBS: dict[str, str] = {}


def tag_blobs() -> dict[str, str]:
    """Path (relative to the worktree) to git blob id, for every file under tasks/python at the tag."""
    if not _TAG_BLOBS:
        r = subprocess.run([git_bin(), "-C", str(ROOT), "ls-tree", "-r", TAG, "--", "tasks/python"],
                           capture_output=True, text=True, check=True)
        for line in r.stdout.splitlines():
            meta, path = line.split("\t", 1)
            _TAG_BLOBS[path] = meta.split()[2]
    return _TAG_BLOBS


def check_frozen(task: str, parts: tuple) -> None:
    """Stop unless the files of the task that are about to be used are byte-identical to the tag."""
    blobs = tag_blobs()
    for part in parts:
        base = TASKS / task / part
        files = [base] if base.is_file() else sorted(base.glob("*.py"))
        if not files:
            sys.exit(f"{task}/{part} is missing")
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            data = f.read_bytes()
            blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
            if blobs.get(rel) != blob:
                sys.exit(f"{rel} is not the file of the tag {TAG}; stopped")


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# --------------------------------------------------------------------------
# endpoints and prices
# --------------------------------------------------------------------------
def fetch_endpoints(model: str) -> dict:
    req = urllib.request.Request(f"https://openrouter.ai/api/v1/models/{model}/endpoints",
                                 headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r).get("data", {})
    eps = []
    for e in d.get("endpoints", []):
        pr = e.get("pricing", {})
        eps.append({"provider": e.get("provider_name"), "tag": e.get("tag"), "quantization": e.get("quantization"),
                    "context_length": e.get("context_length"), "max_completion_tokens": e.get("max_completion_tokens"),
                    "usd_per_m_input": round(float(pr.get("prompt") or 0) * 1e6, 6),
                    "usd_per_m_output": round(float(pr.get("completion") or 0) * 1e6, 6)})
    return {"model": model, "name": d.get("name"), "created": d.get("created"), "fetched_utc": utc_now(), "endpoints": eps}


def print_endpoints(info: dict) -> None:
    print(f"[pilotrep] {info['model']} ({info['name']}): {len(info['endpoints'])} endpoints")
    for e in info["endpoints"]:
        print(f"    {e['provider']:<16} {str(e['tag']):<28} quantization {e['quantization']}, "
              f"{e['usd_per_m_input']} USD per million input tokens, {e['usd_per_m_output']} output")


# --------------------------------------------------------------------------
# events
# --------------------------------------------------------------------------
def read_events(run_root: Path) -> list[dict]:
    p = run_root / "events.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def log_driver(run_root: Path, **payload) -> None:
    run_root.mkdir(parents=True, exist_ok=True)
    with open(run_root / "events.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": utc_now(), "run": run_root.name, **payload}) + "\n")


def blank_state() -> dict:
    return {"started": False, "decision": False, "repair_attempted": False, "repair_result": False,
            "repair_produced_code": None, "no_program": False, "a1_error": False, "a1_empty": False,
            "a2_error": False, "budget_skip": False, "attempt1_public_pass": None, "repair_public_pass": None}


def task_state(events: list[dict]) -> dict[str, dict]:
    """State of the last attempt of every task; a driver_reissue event starts a task again."""
    st: dict[str, dict] = {}
    reruns: dict[str, list] = collections.defaultdict(list)
    for e in events:
        t = e.get("task_id")
        if not t:
            continue
        s = st.setdefault(t, blank_state())
        ev = e.get("event")
        if ev == "driver_reissue":
            st[t] = blank_state()
            reruns[t].append(e.get("reason"))
            continue
        s["started"] = True
        if ev == "api_error" and e.get("attempt") == 1:
            s["a1_error"] = True
        elif ev == "api_call" and e.get("attempt") == 1:
            s["a1_empty"] = bool(e.get("empty_code"))
        elif ev == "api_error" and e.get("attempt") == 2:
            s["a2_error"] = True
        elif ev == "no_program":
            s["no_program"] = True
        elif ev == "budget_skip":
            s["budget_skip"] = True
        elif ev == "repair_decision":
            s["decision"] = True
            s["repair_attempted"] = bool(e.get("repair_attempted"))
            s["attempt1_public_pass"] = e.get("attempt1_public_pass")
        elif ev == "repair_result":
            s["repair_result"] = True
            s["repair_produced_code"] = e.get("repair_produced_code")
            s["repair_public_pass"] = e.get("repair_public_pass")
    for t, s in st.items():
        s["reruns"] = reruns.get(t, [])
        s["complete"] = s["no_program"] or (s["decision"] and (not s["repair_attempted"] or s["repair_result"]))
    return st


def logged_cost(run_root: Path) -> float:
    return sum((e.get("cost_usd") or 0) for e in read_events(run_root) if e.get("event") == "api_call")


def price_bound(run_root: Path) -> float:
    """Tokens of the ledger at the highest listed price of the model; an upper bound when no cost is logged."""
    led, ep = run_root / "cost_ledger.json", run_root / "endpoints.json"
    if not led.exists() or not ep.exists():
        return 0.0
    L, E = json.loads(led.read_text()), json.loads(ep.read_text())
    pi = max([e["usd_per_m_input"] for e in E["endpoints"]] or [0])
    po = max([e["usd_per_m_output"] for e in E["endpoints"]] or [0])
    return (L.get("input_tokens", 0) * pi + L.get("output_tokens", 0) * po) / 1e6


def spent_all() -> float:
    """Cost of all pilot repeat runs so far: the logged cost, or the price bound where no cost was logged."""
    tot = 0.0
    for rr in RUNS.glob(f"{RUN_PREFIX}*"):
        c = logged_cost(rr)
        tot += c if c > 0 else price_bound(rr)
    return tot


# --------------------------------------------------------------------------
# generation
# --------------------------------------------------------------------------
def prepare_task(ws_task: Path, task: str) -> None:
    """Workspace with the description, the public tests and a stub. No reference, no hidden tests."""
    check_frozen(task, ("task.yaml", "tests_public"))
    if ws_task.exists():
        shutil.rmtree(ws_task)
    (ws_task / "src").mkdir(parents=True)
    shutil.copy(TASKS / task / "task.yaml", ws_task / "task.yaml")
    shutil.copytree(TASKS / task / "tests_public", ws_task / "tests_public",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (ws_task / "src" / "solution.py").write_text("def solve(*args, **kwargs):\n    return None\n", encoding="utf-8")


def agent_env(model: str, run_root: Path, token_budget: int) -> dict:
    """Environment of the harness: its defaults, the pilot settings, and no key other than the OpenRouter key."""
    env = {k: v for k, v in os.environ.items()
           if k not in HARNESS_KEYS and (k == "OPENROUTER_API_KEY" or not is_secret_name(k))}
    env.update(PILOT_ENV)
    env["OPENROUTER_TOKEN_BUDGET"] = str(token_budget)
    if PROVIDER_IGNORE[model]:
        env["OPENROUTER_PROVIDER_IGNORE"] = PROVIDER_IGNORE[model]
    env["RUN_ROOT"] = str(run_root)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def run_task(model: str, run_root: Path, task: str, env: dict) -> None:
    ws_task = run_root / "tasks" / "python" / task
    prepare_task(ws_task, task)
    cmd = [sys.executable, str(AGENT), "--task", str(ws_task), "--tests",
           str(ws_task / "tests_public" / "test_solution.py"), "--cache", str(run_root / "cache"),
           "--repair-once", "--model", model]
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if p.returncode != 0:
        print(f"[pilotrep] harness failed on {run_root.name} {task}: {p.stderr.strip()[-300:]}", file=sys.stderr)


def reissue(model: str, run_root: Path, task: str, reason: str) -> None:
    for f in (run_root / "cache" / cache_key(task, model), run_root / "cache" / "attempt1" / cache_key(task, model)):
        f.unlink(missing_ok=True)
    log_driver(run_root, task_id=task, event="driver_reissue", reason=reason)


def generate(model: str, ids: list[str], token_budget: int, usd_cap: float, tag_commit: str) -> None:
    run_root = run_root_of(model)
    run_root.mkdir(parents=True, exist_ok=True)
    info = fetch_endpoints(model)
    if not info["endpoints"]:
        sys.exit(f"{model} has no endpoint")
    if not (run_root / "endpoints.json").exists():
        (run_root / "endpoints.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    (run_root / "driver.json").write_text(json.dumps({
        "script": MARK, "model": model, "tag": TAG, "tag_commit": tag_commit, "harness_sha256": sha_file(AGENT),
        "provider_ignore": PROVIDER_IGNORE[model], "token_budget": token_budget, "usd_cap_all_runs": usd_cap,
        "pilot_env": PILOT_ENV, "harness_variables_removed": HARNESS_KEYS, "updated_utc": utc_now()}, indent=1) + "\n",
        encoding="utf-8")
    env = agent_env(model, run_root, token_budget)

    def one(t: str) -> bool:
        if spent_all() >= usd_cap:
            print(f"[pilotrep] {run_root.name}: cost cap of {usd_cap} USD reached, stopping", file=sys.stderr)
            return False
        run_task(model, run_root, t, env)
        s = task_state(read_events(run_root)).get(t, {})
        if s.get("budget_skip"):
            print(f"[pilotrep] {run_root.name}: token budget reached at {t}, stopping", file=sys.stderr)
            return False
        return True

    st = task_state(read_events(run_root))
    todo = []
    for t in ids:
        s = st.get(t)
        if s and s["complete"]:
            continue
        if s and s["started"]:
            reissue(model, run_root, t, "incomplete_attempt")
        todo.append(t)
    print(f"[pilotrep] {run_root.name}: {len(todo)} of {len(ids)} tasks to generate", flush=True)
    for i, t in enumerate(todo, 1):
        if not one(t):
            sys.exit(2)
        if i % 20 == 0:
            print(f"[pilotrep] {run_root.name}: {i}/{len(todo)} done, cost so far {logged_cost(run_root):.4f} USD", flush=True)
    # one rerun for a task whose first call ended with an API error and no program
    st = task_state(read_events(run_root))
    again = [t for t in ids if st.get(t, {}).get("no_program") and st[t]["a1_error"]
             and "api_error_no_program" not in st[t]["reruns"]]
    if again:
        print(f"[pilotrep] {run_root.name}: rerunning {len(again)} tasks that ended with an API error: {' '.join(again)}", flush=True)
    for t in again:
        reissue(model, run_root, t, "api_error_no_program")
        if not one(t):
            sys.exit(2)
    st = task_state(read_events(run_root))
    done = sum(1 for t in ids if st.get(t, {}).get("complete"))
    print(f"[pilotrep] {run_root.name}: {done}/{len(ids)} tasks complete, cost {logged_cost(run_root):.4f} USD", flush=True)


def print_cost(models: list[str], n_tasks: int) -> None:
    total_proj = 0.0
    for m in models:
        rr = run_root_of(m)
        st = task_state(read_events(rr))
        n = sum(1 for s in st.values() if s["complete"])
        led = json.loads((rr / "cost_ledger.json").read_text()) if (rr / "cost_ledger.json").exists() else {}
        cost, bound = logged_cost(rr), price_bound(rr)
        per = (max(cost, bound) / n) if n else 0.0
        total_proj += per * n_tasks
        print(f"[pilotrep] {m}: {n} tasks, ledger {led}, logged cost {cost:.5f} USD, bound at the highest listed price "
              f"{bound:.5f} USD, per task {per:.5f} USD, projected for {n_tasks} tasks {per * n_tasks:.3f} USD")
    print(f"[pilotrep] projected total for {n_tasks} tasks and {len(models)} models: {total_proj:.3f} USD")


# --------------------------------------------------------------------------
# grading
# --------------------------------------------------------------------------
def grade(models: list[str], ids: list[str], workers: int) -> None:
    """Grade with run_suite of scripts/ext/r3_run.py, the function of the main study. No key is in the environment."""
    for k in [k for k in os.environ if is_secret_name(k)]:
        del os.environ[k]
    left = [k for k in os.environ if is_secret_name(k)]
    if left:
        sys.exit("a key is still in the environment; grading not started")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    from ext.r3_run import run_suite  # noqa: E402

    for m in models:
        run_root = run_root_of(m)
        st = task_state(read_events(run_root))
        work = SCRATCH / run_root.name

        def grade_task(t: str) -> dict:
            s = st.get(t, {})
            final = run_root / "cache" / cache_key(t, m)
            first = run_root / "cache" / "attempt1" / cache_key(t, m)
            rec = {f: "" for f in GRADE_FIELDS}
            present = final.exists() and not s.get("no_program", False)
            rec.update(task=t, program_present=present, repair_attempted=bool(s.get("repair_attempted")))
            if not present:
                rec.update(attempt1_public_pass=False, attempt1_hidden_pass=False, final_public_pass=False,
                           final_hidden_pass=False, final_hidden_pass_regrade=False)
                return rec
            rec["sha256_final"] = sha_file(final)[:16]
            rec["final_public_pass"] = run_suite(t, "tests_public", final, work)
            rec["final_hidden_pass"] = run_suite(t, "tests_hidden", final, work)
            rec["final_hidden_pass_regrade"] = run_suite(t, "tests_hidden", final, work)
            if first.exists():
                rec["sha256_attempt1"] = sha_file(first)[:16]
                if first.read_bytes() == final.read_bytes():
                    rec["attempt1_public_pass"], rec["attempt1_hidden_pass"] = rec["final_public_pass"], rec["final_hidden_pass"]
                else:
                    rec["attempt1_public_pass"] = run_suite(t, "tests_public", first, work)
                    rec["attempt1_hidden_pass"] = run_suite(t, "tests_hidden", first, work)
            return rec

        for t in ids:
            check_frozen(t, ("tests_public", "tests_hidden", "src"))
        with cf.ThreadPoolExecutor(max_workers=workers) as ex:
            rows = list(ex.map(grade_task, ids))
        for t in ids:
            check_frozen(t, ("tests_public", "tests_hidden", "src"))
        with open(run_root / "grades.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=GRADE_FIELDS)
            w.writeheader()
            w.writerows(rows)
        shutil.rmtree(work, ignore_errors=True)
        (run_root / "grading.json").write_text(json.dumps({
            "script": MARK, "function": "run_suite (scripts/ext/r3_run.py)", "graded_utc": utc_now(),
            "tasks": len(rows), "keys_in_environment": 0, "python": sys.version.split()[0]}, indent=1) + "\n",
            encoding="utf-8")
        print(f"[pilotrep] {run_root.name}: programs {sum(1 for r in rows if r['program_present'])}/{len(rows)}, "
              f"final hidden pass {sum(1 for r in rows if r['final_hidden_pass'] is True)}, "
              f"regrade disagreements {sum(1 for r in rows if r['final_hidden_pass'] != r['final_hidden_pass_regrade'])}")


# --------------------------------------------------------------------------
# report
# --------------------------------------------------------------------------
def truth(v) -> bool:
    return str(v) == "True"


def load_grades(run_root: Path) -> dict[str, dict]:
    with open(run_root / "grades.csv", newline="", encoding="utf-8") as f:
        return {r["task"]: r for r in csv.DictReader(f)}


def old_pilot_facts(ids: list[str]) -> dict:
    """Read-only facts of the old pilot: results, second calls, providers, settings, task files."""
    res = json.load(open(OLD_PILOT_JSON))
    out = {"per_model": {}, "results": res}
    last_dec: dict[str, dict] = {}
    for m in MODELS:
        d = RUNS / f"{OLD_PREFIX}{slug(m)}"
        ev = read_events(d)
        dec = {}
        for e in ev:
            if e.get("event") == "repair_decision":
                dec[e["task_id"]] = bool(e.get("repair_attempted"))
        last_dec[m] = dec
        calls = [e for e in ev if e.get("event") == "api_call"]
        info = json.loads((d / "runinfo.json").read_text())
        led = json.loads((d / "cost_ledger.json").read_text())
        out["per_model"][m] = {
            "providers": dict(collections.Counter(e.get("serving_provider") for e in calls).most_common()),
            "served_model": sorted({str(e.get("served_model")) for e in calls}),
            "first_call_utc": min(e["ts"] for e in ev)[:10], "last_call_utc": max(e["ts"] for e in ev)[:10],
            "api_errors": sum(1 for e in ev if e.get("event") == "api_error"),
            "runinfo_provider_ignore": info.get("provider_ignore", ""), "sdk_version": info.get("sdk_version"),
            "python": info.get("python"), "timeout_s": info.get("timeout_s"), "ledger": led,
            "passed_of_frozen": sum(1 for t in ids if res[m].get(t, 0) >= 1.0),
            "second_calls_of_frozen": sum(1 for t in ids if dec.get(t)),
        }
    drafted = sorted({t for m in MODELS for t in res[m]}, key=lambda t: int(t[4:]))
    ceil_all = [t for t in drafted if all(res[m].get(t, 0) >= 1.0 for m in MODELS)]
    out["drafted"] = drafted
    out["ceiling_drafted"] = ceil_all
    out["ceiling_kept"] = [t for t in ceil_all if t in set(ids)]
    out["ceiling_kept_no_second_call"] = [t for t in out["ceiling_kept"] if not any(last_dec[m].get(t) for m in MODELS)]
    # task files then and now: the copy in the last old run folder against the frozen files
    ref = RUNS / f"{OLD_PREFIX}{slug(MODELS[2])}" / "tasks" / "python"
    changed = {}
    for t in ids:
        diff = []
        for rel in ("task.yaml", "tests_public/test_solution.py", "tests_hidden/test_solution.py"):
            a, b = ref / t / rel, TASKS / t / rel
            if not a.exists() or not b.exists() or a.read_bytes() != b.read_bytes():
                diff.append(rel.split("/")[0])
        if diff:
            changed[t] = diff
    out["changed_since_pilot"] = changed
    return out


def report(ids: list[str]) -> None:
    reg = {}
    with open(REGISTER, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            reg[r["task_id"]] = r
    cat = {t: reg[t]["category"] for t in reg}
    old = old_pilot_facts(ids)
    reg_ceiling_kept = sorted(t for t in ids if reg[t].get("pilot") == "ceiling")
    per, grades, states = {}, {}, {}
    for m in MODELS:
        rr = run_root_of(m)
        ev = read_events(rr)
        st = task_state(ev)
        g = load_grades(rr)
        grades[m], states[m] = g, st
        calls = [e for e in ev if e.get("event") == "api_call"]
        errs = [e for e in ev if e.get("event") == "api_error"]
        led = json.loads((rr / "cost_ledger.json").read_text())
        info = json.loads((rr / "runinfo.json").read_text())
        eps = json.loads((rr / "endpoints.json").read_text())
        drv = json.loads((rr / "driver.json").read_text())
        ts = [e["ts"] for e in ev if e.get("ts")]
        per[m] = {
            "run": rr.name, "first_event_utc": min(ts), "last_event_utc": max(ts),
            "tasks": len(ids), "tasks_complete": sum(1 for t in ids if st.get(t, {}).get("complete")),
            "programs": sum(1 for t in ids if truth(g[t]["program_present"])),
            "passed_final_hidden": sum(1 for t in ids if truth(g[t]["final_hidden_pass"])),
            "passed_initial_hidden": sum(1 for t in ids if truth(g[t]["attempt1_hidden_pass"])),
            "passed_final_public": sum(1 for t in ids if truth(g[t]["final_public_pass"])),
            "regrade_disagreements": sum(1 for t in ids if g[t]["final_hidden_pass"] != g[t]["final_hidden_pass_regrade"]),
            "second_calls": sum(1 for t in ids if st.get(t, {}).get("repair_attempted")),
            "second_calls_without_program": sum(1 for t in ids if st.get(t, {}).get("repair_attempted")
                                                and st[t].get("repair_produced_code") is False),
            "second_call_api_errors": sum(1 for t in ids if st.get(t, {}).get("a2_error")),
            "api_calls": len(calls), "api_errors": len(errs),
            "api_error_types": dict(collections.Counter(e.get("error_type") for e in errs)),
            "empty_replies": sum(1 for e in calls if e.get("empty_code")),
            "truncated_replies": sum(1 for e in calls if e.get("truncated")),
            "reruns_api_error_no_program": sorted(t for t in ids if "api_error_no_program" in st.get(t, {}).get("reruns", [])),
            "restarts_incomplete_attempt": sorted(t for t in ids if "incomplete_attempt" in st.get(t, {}).get("reruns", [])),
            "no_program_tasks": sorted(t for t in ids if not truth(g[t]["program_present"])),
            "providers": dict(collections.Counter(e.get("serving_provider") for e in calls).most_common()),
            "served_model": sorted({str(e.get("served_model")) for e in calls}),
            "ledger": led, "tokens_in_events": sum((e.get("prompt_tokens") or 0) for e in calls),
            "tokens_out_events": sum((e.get("completion_tokens") or 0) for e in calls),
            "cost_usd_logged": round(sum((e.get("cost_usd") or 0) for e in calls), 6),
            "calls_without_logged_cost": sum(1 for e in calls if e.get("cost_usd") is None),
            "cost_usd_bound_highest_price": round(price_bound(rr), 6),
            "runinfo": info, "endpoints": eps, "driver": drv,
        }

    def passed(m, t):
        return truth(grades[m][t]["final_hidden_pass"])

    ceiling = [t for t in ids if all(passed(m, t) for m in MODELS)]
    ceiling_first = [t for t in ceiling if not any(states[m].get(t, {}).get("repair_attempted") for m in MODELS)]
    ceiling_initial = [t for t in ids if all(truth(grades[m][t]["attempt1_hidden_pass"]) for m in MODELS)]
    old36 = old["ceiling_kept"]
    again = [t for t in old36 if t in set(ceiling)]
    new = [t for t in ceiling if t not in set(old36)]
    lost = [t for t in old36 if t not in set(ceiling)]
    changed = old["changed_since_pilot"]
    by_cat = []
    for c in CATEGORIES:
        drafted = [t for t in old["drafted"] if cat[t] == c]
        kept = [t for t in ids if cat[t] == c]
        by_cat.append({"category": c, "drafted": len(drafted), "quota": len(drafted) // 4, "frozen_tasks": len(kept),
                       "old_ceiling_drafted": sum(1 for t in old["ceiling_drafted"] if cat[t] == c),
                       "old_ceiling_kept": sum(1 for t in old36 if cat[t] == c),
                       "ceiling_repeat": sum(1 for t in ceiling if cat[t] == c),
                       "ceiling_repeat_no_second_call": sum(1 for t in ceiling_first if cat[t] == c)})
    for r in by_cat:
        r["over_quota"] = max(0, r["ceiling_repeat"] - r["quota"])
    none_pass = [t for t in ids if not any(passed(m, t) for m in MODELS)]
    data = {
        "script": MARK, "written_utc": utc_now(), "tag": TAG, "tag_commit": per[MODELS[0]]["driver"]["tag_commit"],
        "tasks": len(ids), "models": MODELS, "per_model": per,
        "ceiling": ceiling, "ceiling_no_second_call": ceiling_first, "ceiling_on_initial_programs": ceiling_initial,
        "no_model_passes": none_pass, "by_category": by_cat,
        "old_pilot": {"ceiling_kept": old36, "ceiling_kept_in_register": reg_ceiling_kept,
                      "ceiling_drafted": old["ceiling_drafted"], "ceiling_kept_no_second_call": old["ceiling_kept_no_second_call"],
                      "per_model": old["per_model"], "changed_since_pilot": changed},
        "old_ceiling_again": again, "new_ceiling": new, "old_ceiling_lost": lost,
        "cost_usd_logged_total": round(sum(per[m]["cost_usd_logged"] for m in MODELS), 6),
        "requests_total": sum(per[m]["ledger"]["requests"] for m in MODELS),
        "input_tokens_total": sum(per[m]["ledger"]["input_tokens"] for m in MODELS),
        "output_tokens_total": sum(per[m]["ledger"]["output_tokens"] for m in MODELS),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        head = ["task", "category", "source_script"]
        for m in MODELS:
            s = slug(m).split("__")[0]
            head += [f"{s}_program", f"{s}_second_call", f"{s}_initial_hidden_pass", f"{s}_final_hidden_pass", f"{s}_old_pilot_pass"]
        head += ["ceiling_repeat", "ceiling_repeat_no_second_call", "ceiling_old_pilot", "files_changed_since_old_pilot"]
        w.writerow(head)
        for t in ids:
            row = [t, cat[t], MARK]
            for m in MODELS:
                g = grades[m][t]
                row += [int(truth(g["program_present"])), int(bool(states[m].get(t, {}).get("repair_attempted"))),
                        int(truth(g["attempt1_hidden_pass"])), int(truth(g["final_hidden_pass"])),
                        int(old["results"][m].get(t, 0) >= 1.0)]
            row += [int(t in set(ceiling)), int(t in set(ceiling_first)), int(t in set(old36)), " ".join(changed.get(t, []))]
            w.writerow(row)
    OUT_MD.write_text(render(data, cat), encoding="utf-8")
    print(f"[pilotrep] ceiling {len(ceiling)}/{len(ids)}; old ceiling again {len(again)}/{len(old36)}; new {len(new)}; "
          f"without a second call {len(ceiling_first)}; cost {data['cost_usd_logged_total']:.4f} USD")
    print(f"[pilotrep] wrote {OUT_MD}, {OUT_JSON}, {OUT_CSV}")


def render(d: dict, cat: dict) -> str:
    per, old = d["per_model"], d["old_pilot"]
    n = d["tasks"]
    L: list[str] = []
    A = L.append
    first = min(per[m]["first_event_utc"] for m in MODELS)[:10]
    last = max(per[m]["last_event_utc"] for m in MODELS)[:10]
    A("# Repeat of the discrimination pilot on the frozen v2 tasks")
    A("")
    A(f"Written by `scripts/ext/{MARK}` from the stored results. Per task values are in `pilot_repeat.csv`, "
      "all counts and the task lists are in `pilot_repeat.json`.")
    A("")
    A("## Run")
    A("")
    A(f"- Date of the calls (UTC): {first}" + ("" if first == last else f" to {last}") + ".")
    A(f"- Tasks: the {n} v2 tasks of the tag `{d['tag']}` (commit `{d['tag_commit'][:8]}`). The script checked that "
      "`tasks/` is identical to the tag before it started.")
    A("- One run per model. Run folders: " + ", ".join(f"`.agent_runs/{per[m]['run']}/`" for m in MODELS) + ".")
    i0 = per[MODELS[0]]["runinfo"]
    A(f"- Generation: `scripts/agents/openrouter_agent.py` (file sha256 `{per[MODELS[0]]['driver']['harness_sha256'][:16]}`), "
      f"{i0['prompt_variant']} prompt, temperature {i0['temperature']:g}, {i0['max_output_tokens']:,} output tokens, "
      f"timeout {i0['timeout_s']:g} s, first {i0.get('excerpt_lines', 80)} lines of the public test file in the prompt, "
      "one second call when the initial program fails the public tests, PYTHONHASHSEED=0. "
      "No top_p, seed, reasoning setting or provider list was sent.")
    A("- A task whose first call ended with an API error and no program was run again once at the end of the run.")
    A("- Grading: `run_suite` of `scripts/ext/r3_run.py`, the function of the main study, on the frozen hidden suites. "
      "Every final program was graded twice. A task counts as passed when the hidden suite ends with no failure. "
      "The grading process had no API key in its environment.")
    A("")
    A("## Models and endpoints")
    A("")
    A("| model | endpoints listed at the start (provider, tag, quantization, USD per million input and output tokens) | provider excluded | providers that served the calls | model name returned |")
    A("|---|---|---|---|---|")
    for m in MODELS:
        p = per[m]
        eps = "; ".join(f"{e['provider']} `{e['tag']}` {e['quantization']} {e['usd_per_m_input']:g} / {e['usd_per_m_output']:g}"
                        for e in p["endpoints"]["endpoints"])
        prov = ", ".join(f"{k} {v}" for k, v in p["providers"].items()) or "none"
        A(f"| `{m}` | {eps} | {p['runinfo'].get('provider_ignore') or 'none'} | {prov} | {', '.join(p['served_model'])} |")
    A("")
    A("## Results per model")
    A("")
    A(f"| model | tasks with a program | passed hidden suite (of {n}) | passed with the initial program | second calls | API errors | tasks run again | old pilot, passed (same {n} tasks) | old pilot, second calls |")
    A("|---|---|---|---|---|---|---|---|---|")
    for m in MODELS:
        p, o = per[m], old["per_model"][m]
        A(f"| `{m}` | {p['programs']} | {p['passed_final_hidden']} | {p['passed_initial_hidden']} | {p['second_calls']} | "
          f"{p['api_errors']} | {len(p['reruns_api_error_no_program'])} | {o['passed_of_frozen']} | {o['second_calls_of_frozen']} |")
    A("")
    dis = sum(per[m]["regrade_disagreements"] for m in MODELS)
    A(f"The two gradings of the final programs disagree on {dis} programs.")
    for m in MODELS:
        p = per[m]
        notes = []
        if p["no_program_tasks"]:
            notes.append(f"no program for {', '.join(p['no_program_tasks'])}")
        if p["reruns_api_error_no_program"]:
            notes.append(f"run again after an API error: {', '.join(p['reruns_api_error_no_program'])}")
        if p["restarts_incomplete_attempt"]:
            notes.append(f"started again after an interrupted attempt: {', '.join(p['restarts_incomplete_attempt'])}")
        if p["api_error_types"]:
            notes.append("API errors by type: " + ", ".join(f"{k} {v}" for k, v in p["api_error_types"].items()))
        if p["second_call_api_errors"]:
            notes.append(f"{p['second_call_api_errors']} second calls ended with an API error, so the initial program was graded")
        if p["second_calls_without_program"]:
            notes.append(f"{p['second_calls_without_program']} second calls returned no program, so the initial program was graded")
        if p["empty_replies"]:
            notes.append(f"{p['empty_replies']} replies held no program text")
        if p["truncated_replies"]:
            notes.append(f"{p['truncated_replies']} replies stopped at the output limit")
        if notes:
            A(f"`{m}`: " + "; ".join(notes) + ".")
    A("")
    A("## Ceiling count")
    A("")
    c, cf_, ci = d["ceiling"], d["ceiling_no_second_call"], d["ceiling_on_initial_programs"]
    A(f"- Tasks whose final program passes the hidden suite for all three models: {len(c)} of {n}.")
    A(f"- Of these, tasks where no model made a second call: {len(cf_)}. "
      f"In the old pilot this count was {len(old['ceiling_kept_no_second_call'])} of the {len(old['ceiling_kept'])} kept ceiling tasks.")
    A(f"- Tasks whose initial program passes the hidden suite for all three models: {len(ci)}.")
    A(f"- Tasks that no model passes: {len(d['no_model_passes'])}.")
    A(f"- Old pilot: {len(old['ceiling_drafted'])} of 215 drafted tasks were at the ceiling and {len(old['ceiling_kept'])} of them "
      f"are among the {n} frozen tasks (the register marks {len(old['ceiling_kept_in_register'])}).")
    A(f"- Of the {len(old['ceiling_kept'])} old ceiling tasks, {len(d['old_ceiling_again'])} are at the ceiling again and "
      f"{len(d['old_ceiling_lost'])} are not. {len(d['new_ceiling'])} tasks are at the ceiling now and were not in the old pilot.")
    ch = old["changed_since_pilot"]
    A(f"- {len(ch)} of the {n} tasks have a description, public test file or hidden test file that differs from the copy in the old "
      f"pilot folder. This holds for {sum(1 for t in d['old_ceiling_lost'] if t in ch)} of the {len(d['old_ceiling_lost'])} old ceiling "
      f"tasks that are no longer at the ceiling and for {sum(1 for t in d['new_ceiling'] if t in ch)} of the {len(d['new_ceiling'])} new ones.")
    A("")
    A("Old ceiling tasks no longer at the ceiling: " + (", ".join(d["old_ceiling_lost"]) or "none") + ".")
    A("")
    A("New ceiling tasks: " + (", ".join(d["new_ceiling"]) or "none") + ".")
    A("")
    A("## Ceiling count per category")
    A("")
    A("The quota of the old pilot is one quarter of the drafted tasks of the category, rounded down (PROCESS.md step 7). "
      "Categories are those of the register.")
    A("")
    A("| category | drafted | quota | frozen tasks | old pilot ceiling, drafted | old pilot ceiling, kept | ceiling in this run | of these without a second call | above the quota |")
    A("|---|---|---|---|---|---|---|---|---|")
    for r in d["by_category"]:
        A(f"| {r['category']} | {r['drafted']} | {r['quota']} | {r['frozen_tasks']} | {r['old_ceiling_drafted']} | "
          f"{r['old_ceiling_kept']} | {r['ceiling_repeat']} | {r['ceiling_repeat_no_second_call']} | {r['over_quota']} |")
    bc = d["by_category"]
    A(f"| all | {sum(r['drafted'] for r in bc)} | {sum(r['quota'] for r in bc)} | {sum(r['frozen_tasks'] for r in bc)} | "
      f"{sum(r['old_ceiling_drafted'] for r in bc)} | {sum(r['old_ceiling_kept'] for r in bc)} | {sum(r['ceiling_repeat'] for r in bc)} | "
      f"{sum(r['ceiling_repeat_no_second_call'] for r in bc)} | {sum(r['over_quota'] for r in bc)} |")
    A("")
    over = [r["category"] for r in bc if r["over_quota"]]
    A("Categories above the quota in this run: " + (", ".join(over) if over else "none") + ".")
    A("")
    A("## Cost and tokens")
    A("")
    A("| model | requests | input tokens | output tokens | cost logged by OpenRouter (USD) | calls without a logged cost | tokens at the highest listed price (USD) |")
    A("|---|---|---|---|---|---|---|")
    for m in MODELS:
        p = per[m]
        A(f"| `{m}` | {p['ledger']['requests']} | {p['ledger']['input_tokens']:,} | {p['ledger']['output_tokens']:,} | "
          f"{p['cost_usd_logged']:.4f} | {p['calls_without_logged_cost']} | {p['cost_usd_bound_highest_price']:.4f} |")
    A(f"| all | {d['requests_total']} | {d['input_tokens_total']:,} | {d['output_tokens_total']:,} | {d['cost_usd_logged_total']:.4f} | "
      f"{sum(per[m]['calls_without_logged_cost'] for m in MODELS)} | {sum(per[m]['cost_usd_bound_highest_price'] for m in MODELS):.4f} |")
    A("")
    A(f"Requests and tokens are those of `cost_ledger.json`, which counts calls that returned a response. "
      f"The token budget of the harness was set to {per[MODELS[0]]['driver']['token_budget']:,} tokens per run and was not reached. "
      f"The old pilot used {sum(old['per_model'][m]['ledger']['requests'] for m in MODELS)} requests, "
      f"{sum(old['per_model'][m]['ledger']['input_tokens'] for m in MODELS):,} input and "
      f"{sum(old['per_model'][m]['ledger']['output_tokens'] for m in MODELS):,} output tokens for 215 tasks.")
    A("")
    A("## Differences from the old pilot that could not be removed")
    A("")
    k = 0

    def item(text: str) -> None:
        nonlocal k
        k += 1
        A(f"{k}. {text}")

    novita_listed = [m for m in MODELS if any("novita" in str(e["provider"]).lower() for e in per[m]["endpoints"]["endpoints"])]
    od = sorted({old["per_model"][m]["first_call_utc"] for m in MODELS} | {old["per_model"][m]["last_call_utc"] for m in MODELS})
    item(f"Date. The old pilot ran from {od[0]} to {od[-1]}. This run was made on {first}" + ("" if first == last else f" to {last}") + ".")
    item("Model snapshot. The identifiers are the same and the returned model name is the identifier in both runs. "
         "Whether the providers serve the same weights and the same serving software as in September cannot be checked from the responses.")
    prov = []
    for m in MODELS:
        o = ", ".join(f"{a} {b}" for a, b in old["per_model"][m]["providers"].items())
        nw = ", ".join(f"{a} {b}" for a, b in per[m]["providers"].items())
        prov.append(f"`{m}`: then {o}; now {nw}")
    item("Providers (calls served). " + ". ".join(prov) + ". The set of endpoints that OpenRouter lists has changed since September, "
         "and quantization may differ between providers.")
    item("Provider exclusion. This run uses the value in the `runinfo.json` of each old run folder (none for DeepSeek, Novita for "
         "Mistral and Qwen). That file holds the setting of the last call only. From the old run scripts and the commit dates, the old "
         "DeepSeek and Mistral runs were made without an exclusion for task200 to task373 and with Novita excluded for task374 to "
         "task414, the DeepSeek rerun of 39 tasks was made without it, and the whole Qwen run had Novita excluded. Novita served no "
         "call in any old run. " + ("At the start of this run it was not among the listed endpoints of the three models, so the "
         "exclusion had no effect on routing here." if not novita_listed else
         "At the start of this run it was among the listed endpoints of " + ", ".join(f"`{m}`" for m in novita_listed) + "."))
    item("Harness. Since the pilot, the commits b57ba49d (2026-11-11) and 2dbb8959 (2026-11-15) added optional controls to "
         "`openrouter_agent.py` (temperature omission, top_p, seed, provider lists, reasoning, a lenient extraction rule, storage of raw "
         "replies), a file lock on the token ledger, and more logged fields (cost, routing settings). Each control is read from an "
         "environment variable, and the script removes all of these variables before it starts the harness, so the request holds the "
         "same fields as in the pilot (model, the two messages, max_tokens, temperature, timeout, and the provider exclusion where set). "
         "The working copy also has an uncommitted change. It reads the number of public test lines shown in the first call from "
         "`OPENROUTER_EXCERPT_LINES`, with a default of 80, and writes that number to `runinfo.json`. The variable was not set, the "
         f"`runinfo.json` of this run records {i0.get('excerpt_lines', 'no value')} lines, and 80 is the fixed value of the old code, "
         "so the change does not affect the prompt of this run.")
    o0 = old["per_model"][MODELS[0]]
    same_sdk = all(old["per_model"][m]["sdk_version"] == per[m]["runinfo"]["sdk_version"] and
                   old["per_model"][m]["python"] == per[m]["runinfo"]["python"] for m in MODELS)
    item(f"Client. openai SDK {i0['sdk_version']} and Python {i0['python']} in this run; {o0['sdk_version']} and {o0['python']} in the old pilot"
         + (" (the same)." if same_sdk else "."))
    item("Workspace. The old pilot copied the whole task folder into the run folder and replaced the reference with a stub. This run "
         "copies only `task.yaml` and the public tests, as the main study does. The harness reads only these two, so the prompt is "
         "built from the same files.")
    item("Grading. The old pilot graded with `runner/codeassay_runner.py` (hidden suite run in the run folder, 60 second limit, pass when "
         "the share of passed tests is 1.0). This run grades with `run_suite` of the main study (isolated folder, 180 second limit, pass "
         "when pytest ends with no failure), so that the count can be set beside the main study. The runner was not used because it "
         "also starts tools that are not needed here, one of which may contact an outside service.")
    item("Reruns. The old pilot reran the 39 DeepSeek tasks that hit a connection error one day later. This run reruns such a task once "
         "at the end of the same run.")
    item("Order of the runs. The old runs were made one after another on two days. The three runs here were made side by side, "
         "each with one task at a time.")
    item(f"Tasks. The old pilot ran the 215 drafted tasks in their state of early September. This run uses the {n} frozen tasks; "
         f"{len(ch)} of them differ from the piloted copy in the description or the tests, and the 14 dropped tasks were not run.")
    item("Repetition. Both pilots are single runs. Outcomes at temperature 0 can differ between two runs of the same model, "
         "so part of the difference between the two ceiling counts may come from run to run variation.")
    A("")
    return "\n".join(L)


# --------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--limit", type=int, default=0, help="run only the first N tasks (the remaining tasks follow in a later call)")
    ap.add_argument("--token-budget", type=int, default=DEFAULT_TOKEN_BUDGET)
    ap.add_argument("--usd-cap", type=float, default=DEFAULT_USD_CAP)
    ap.add_argument("--workers", type=int, default=6)
    for flag in ("--check", "--dry-run", "--generate", "--cost", "--grade", "--report"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args()
    for m in a.models:
        if m not in MODELS:
            sys.exit(f"{m} is not a pilot model")
    ids = v2_ids()
    guard_paths(a.models)
    if len(ids) != 201:
        sys.exit(f"expected 201 frozen tasks, found {len(ids)}")
    if a.check or a.dry_run or a.generate:
        if "OPENROUTER_API_KEY" not in os.environ:
            sys.exit("OPENROUTER_API_KEY not set (set -a; . ./.env; set +a)")
    if a.check or a.dry_run:
        for m in a.models:
            info = fetch_endpoints(m)
            print_endpoints(info)
            if not info["endpoints"]:
                sys.exit(f"{m} has no endpoint")
    if a.dry_run:
        commit = guard_tasks(ids)
        for m in a.models:
            env = agent_env(m, run_root_of(m), a.token_budget)
            shown = {k: env[k] for k in sorted(env) if k.startswith(("OPENROUTER_", "PYTHONHASHSEED", "RUN_ROOT")) and not is_secret_name(k)}
            print(f"[pilotrep] {m}: run folder {run_root_of(m)} (exists: {run_root_of(m).exists()})")
            print(f"    harness settings {shown}")
            print(f"    keys passed to the harness: {sorted(k for k in env if is_secret_name(k))}")
        print(f"[pilotrep] dry run ok: {len(a.models)} models, {len(ids)} tasks at {TAG} ({commit[:8]}), no generation call made")
        return
    if a.generate:
        commit = guard_tasks(ids)
        todo = ids[: a.limit] if a.limit else ids
        for m in a.models:
            generate(m, todo, a.token_budget, a.usd_cap, commit)
    if a.cost:
        print_cost(a.models, len(ids))
    if a.grade:
        guard_tasks(ids)
        grade(a.models, ids, a.workers)
    if a.report:
        report(ids)


if __name__ == "__main__":
    main()
