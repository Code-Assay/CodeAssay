#!/usr/bin/env python3
"""Repetition driver for the r3 runs (journal extension).

One run is one model, one prompt and one repetition over a task set:
  .agent_runs/r3-<slug>-<std|sec>-rep<k>/

The protocol is the r2 protocol: an initial attempt plus at most one
public-test-guided repair, 16,384 output tokens, temperature 0 where the model
accepts it, PYTHONHASHSEED=0. Generation goes through
scripts/agents/openrouter_agent.py with the per-model settings of
configs/r3_panel.json. Nothing here writes into an r2 run directory.

What the driver adds to the agent:
  * a workspace per task that holds only task.yaml, tests_public and a stub
    solution, so neither the reference nor the hidden tests are present where
    the agent runs;
  * resume: a task whose attempt is complete in events.jsonl is skipped, so a
    rerun never gives a task a second repair;
  * reissue: a task whose call failed at the provider (rate limit, timeout,
    server error), in the first attempt or in the repair, is started again from
    scratch after a wait, up to six times with growing waits, one task at a
    time, and a longer timeout. A model entry may set max_jobs in the panel
    file to cap its parallel calls where the provider's shared rate limit is low. This is an infrastructure retry, not a second repair; every one is
    logged as a driver_reissue event;
  * grading on the hidden and public tests, every final program graded twice,
    written to <run>/grades.csv.

Safety and control:
  * every finished task is on disk at once (events.jsonl, cache/), and
    <run>/checkpoint.json is rewritten every 25 tasks, on a pause and at the end;
  * a finished and graded run is archived to checkpoints/r3/<run>.tar.gz with
    its sha256 in checkpoints/r3/MANIFEST.csv; a paused run is archived as
    <run>.partial.tar.gz;
  * pause: `--pause` (or Ctrl-C, or SIGTERM) lets the calls in flight finish,
    starts no new task, writes the checkpoint and exits. `--resume` clears the
    pause and starts the last command again; finished tasks are skipped;
  * `--budget-usd X` pauses in the same way once the cost logged by OpenRouter
    over all runs in the runs directory reaches X;
  * `--status` prints the progress and cost of every run;
  * `--name G --detach` starts the command as its own process that outlives
    the terminal (log in <runs dir>/logs/G.log). Several named groups can run
    side by side; `--pause` stops all of them and `--resume` starts every
    recorded group again.

Usage (source .env first: set -a; . ./.env; set +a):
  python scripts/ext/r3_run.py --models gemma3-4b --prompts std --reps 1 --tasks task200 task201
  python scripts/ext/r3_run.py --models panel --prompts std sec --reps 1 2 3 4 5 --task-set all --jobs 8
  python scripts/ext/r3_run.py --models all --plan          # print the runs, call nothing
  python scripts/ext/r3_run.py --models gemma3-4b --grade-only
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tarfile
import threading
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ext.v2_common import ROOT, TASKS, v1_ids, v2_ids  # noqa: E402

AGENT = ROOT / "scripts" / "agents" / "openrouter_agent.py"
PANEL = ROOT / "configs" / "r3_panel.json"
RUNS = ROOT / ".agent_runs"
SCRATCH = ROOT / ".verify_scratch"
VARIANT = {"std": "standard", "sec": "secure"}
CKPT_DIR = ROOT / "checkpoints" / "r3"
CKPT_EVERY = 25
REISSUE_WAITS_S = [30, 60, 120, 240, 480, 600]
STOP = threading.Event()       # set by a signal, the pause file, or the budget guard
STOP_REASON = {"why": ""}
CKPT_LOCK = threading.Lock()
GRADE_FIELDS = ["task", "program_present", "repair_attempted", "attempt1_public_pass",
                "attempt1_hidden_pass", "final_public_pass", "final_hidden_pass",
                "final_hidden_pass_regrade", "sha256_attempt1", "sha256_final"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def runs_dir(sub: str | None) -> Path:
    return RUNS / sub if sub else RUNS


def pause_file(base: Path) -> Path:
    return base / "R3_PAUSE"


def request_stop(why: str) -> None:
    if not STOP.is_set():
        STOP_REASON["why"] = why
        STOP.set()
        print(f"[r3] stopping after the calls in flight: {why}", file=sys.stderr)


def check_stop(base: Path) -> bool:
    if not STOP.is_set() and pause_file(base).exists():
        request_stop("pause requested")
    return STOP.is_set()


def run_cost(run_root: Path) -> float:
    return sum((e.get("cost_usd") or 0) for e in read_events(run_root) if e.get("event") == "api_call")


def all_runs(base: Path) -> list[Path]:
    return sorted(p for p in base.glob("r3-*-rep*") if p.is_dir())


def write_checkpoint(run_root: Path, m: dict, prompt: str, rep: int, tasks: list[str], status: str) -> dict:
    ev = read_events(run_root)
    st = task_state(ev)
    ck = {
        "run": run_root.name, "model": m["id"], "prompt": prompt, "rep": rep, "status": status,
        "tasks_total": len(tasks),
        "tasks_complete": sum(1 for t in tasks if st.get(t, {}).get("complete")),
        "repairs_attempted": sum(1 for t in tasks if st.get(t, {}).get("repair_attempted")),
        "api_calls": sum(1 for e in ev if e.get("event") == "api_call"),
        "api_errors": sum(1 for e in ev if e.get("event") == "api_error"),
        "cost_usd": round(sum((e.get("cost_usd") or 0) for e in ev if e.get("event") == "api_call"), 6),
        "graded": (run_root / "grades.csv").exists() and status == "graded",
        "updated_utc": utc_now(),
    }
    with CKPT_LOCK:
        tmp = run_root / f"checkpoint.json.{os.getpid()}.{threading.get_ident()}.tmp"
        tmp.write_text(json.dumps(ck, indent=2) + "\n", encoding="utf-8")
        tmp.replace(run_root / "checkpoint.json")
    return ck


def archive_run(run_root: Path, base: Path, partial: bool) -> None:
    """Second copy of a run outside .agent_runs. The per-task workspace is left out; cache/ holds the programs."""
    dest_dir = CKPT_DIR / base.relative_to(RUNS) if base != RUNS else CKPT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    final = dest_dir / f"{run_root.name}.tar.gz"
    part = dest_dir / f"{run_root.name}.partial.tar.gz"
    dest = part if partial else final
    tmp = dest.with_suffix(".tmp")
    with tarfile.open(tmp, "w:gz") as tar:
        for item in sorted(run_root.iterdir()):
            if item.name in ("tasks",) or item.name.endswith(".lock"):
                continue
            tar.add(item, arcname=f"{run_root.name}/{item.name}")
    tmp.replace(dest)
    if not partial:
        part.unlink(missing_ok=True)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    with open(dest_dir / "MANIFEST.csv", "a", encoding="utf-8") as f:
        f.write(f"{utc_now()},{dest.name},{'partial' if partial else 'final'},{digest}\n")


def alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def command_files(base: Path) -> list[Path]:
    return sorted(base.glob("r3_command_*.json"))


def launch_detached(base: Path, name: str, argv: list[str]) -> int:
    """Start the driver as its own session so it outlives the terminal; keep the machine awake while it runs."""
    (base / "logs").mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(Path(__file__).resolve())] + argv
    if shutil.which("caffeinate"):
        cmd = ["caffeinate", "-i"] + cmd
    log = open(base / "logs" / f"{name}.log", "a", encoding="utf-8")
    log.write(f"\n=== {utc_now()} start: {' '.join(argv)}\n")
    log.flush()
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                            start_new_session=True, cwd=str(ROOT),
                            env={**os.environ, "PYTHONUNBUFFERED": "1"})
    return proc.pid


def print_status(base: Path) -> None:
    total = 0.0
    print(f"runs directory: {base}")
    print(f"pause flag: {'SET' if pause_file(base).exists() else 'not set'}")
    for cf_ in command_files(base):
        c = json.loads(cf_.read_text())
        print(f"  group {c.get('name'):12s} pid {c.get('pid')} {'RUNNING' if alive(c.get('pid')) else 'not running'}")
    by_status: dict[str, int] = {}
    for r in all_runs(base):
        ck = json.loads((r / "checkpoint.json").read_text()) if (r / "checkpoint.json").exists() else {}
        by_status[ck.get("status", "started")] = by_status.get(ck.get("status", "started"), 0) + 1
    print(f"runs by status: {by_status}")
    for r in all_runs(base):
        ck = json.loads((r / "checkpoint.json").read_text()) if (r / "checkpoint.json").exists() else {}
        cost = run_cost(r)
        total += cost
        print(f"  {r.name:44s} {ck.get('status', 'no checkpoint'):10s} "
              f"{ck.get('tasks_complete', '?')}/{ck.get('tasks_total', '?')} tasks  {cost:8.4f} USD")
    print(f"total cost logged: {total:.4f} USD over {len(all_runs(base))} runs")


def load_panel() -> tuple[dict, list[dict]]:
    d = json.loads(PANEL.read_text(encoding="utf-8"))
    return d["defaults"], d["models"]


def select_models(models: list[dict], wanted: list[str]) -> list[dict]:
    out = []
    for w in wanted:
        if w == "all":
            hit = [m for m in models if m["arm"] in ("panel", "bridge")]
        elif w in ("panel", "bridge", "candidate"):
            hit = [m for m in models if m["arm"] == w]
        else:
            hit = [m for m in models if m["slug"] == w]
        if not hit:
            sys.exit(f"unknown model or arm: {w}")
        out += [m for m in hit if m not in out]
    return out


def model_env(m: dict, defaults: dict, timeout_s: float) -> dict:
    """Environment for the agent. Unset keys mean the parameter is not sent."""
    env = {
        "OPENROUTER_TEMPERATURE": str(defaults["temperature"]),
        "OPENROUTER_MAX_OUTPUT_TOKENS": str(defaults["max_output_tokens"]),
        "OPENROUTER_TOKEN_BUDGET": str(defaults["token_budget"]),
        "OPENROUTER_TIMEOUT_S": str(timeout_s),
        "OPENROUTER_PROVIDER_ONLY": ",".join(m["provider_only"]),
        "OPENROUTER_ALLOW_FALLBACKS": "0",
        "OPENROUTER_REQUIRE_PARAMETERS": "1",
        "PYTHONHASHSEED": "0",
    }
    if m.get("omit_temperature"):
        env["OPENROUTER_OMIT_TEMPERATURE"] = "1"
    if m.get("top_p") is not None:
        env["OPENROUTER_TOP_P"] = str(m["top_p"])
    if m.get("seed") is not None:
        env["OPENROUTER_SEED"] = str(m["seed"])
    if m.get("reasoning"):
        env["OPENROUTER_REASONING"] = m["reasoning"]
    return env


R3_KEYS = ["OPENROUTER_OMIT_TEMPERATURE", "OPENROUTER_TOP_P", "OPENROUTER_SEED", "OPENROUTER_PROVIDER_ONLY",
           "OPENROUTER_PROVIDER_ORDER", "OPENROUTER_PROVIDER_IGNORE", "OPENROUTER_QUANTIZATIONS",
           "OPENROUTER_ALLOW_FALLBACKS", "OPENROUTER_REQUIRE_PARAMETERS", "OPENROUTER_REASONING",
           "OPENROUTER_MODEL"]


def cache_key(task: str, model_id: str, prompt: str) -> str:
    return f"{task}__{model_id.replace('/', '__')}__{VARIANT[prompt]}.py"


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


def task_state(events: list[dict]) -> dict[str, dict]:
    """Per task: complete (attempt finished), repair_attempted, no_program, repair_api_error.

    model_no_program: the first attempt returned a response that stopped at the output limit
    (finish reason "length") with no program. That is a result of the model, not a provider
    error, so the task is complete with no program and is not reissued. The flag stays set
    after a driver_reissue, so the first such response is the recorded result.
    """
    st: dict[str, dict] = {}
    sticky: set[str] = set()
    a1_truncated: dict[str, bool] = {}
    for e in events:
        t = e.get("task_id")
        if not t:
            continue
        s = st.setdefault(t, {"decision": False, "repair_attempted": False, "repair_result": False, "no_program": False, "repair_api_error": False})
        if e.get("event") == "driver_reissue":
            st[t] = {"decision": False, "repair_attempted": False, "repair_result": False, "no_program": False, "repair_api_error": False}
        elif e.get("event") == "repair_decision":
            s["decision"] = True
            s["repair_attempted"] = bool(e.get("repair_attempted"))
        elif e.get("event") == "repair_result":
            s["repair_result"] = True
        elif e.get("event") == "api_call" and e.get("attempt") == 1:
            a1_truncated[t] = e.get("finish_reason") == "length" and bool(e.get("empty_code"))
        elif e.get("event") == "api_error" and e.get("attempt") == 1:
            a1_truncated[t] = False
        elif e.get("event") == "no_program":
            s["no_program"] = True
            if a1_truncated.get(t):
                sticky.add(t)
        elif e.get("event") == "api_error" and e.get("attempt") == 2:
            # the repair call failed at the provider, so the task did not get its repair
            s["repair_api_error"] = True
    for t, s in st.items():
        s["model_no_program"] = t in sticky
        s["complete"] = s["model_no_program"] or (
            s["decision"] and (not s["repair_attempted"] or (s["repair_result"] and not s["repair_api_error"])))
    return st


def prepare_task(ws_task: Path, task: str) -> None:
    """Workspace with the description, the public tests and a stub. No reference, no hidden tests."""
    if ws_task.exists():
        shutil.rmtree(ws_task)
    (ws_task / "src").mkdir(parents=True)
    shutil.copy(TASKS / task / "task.yaml", ws_task / "task.yaml")
    shutil.copytree(TASKS / task / "tests_public", ws_task / "tests_public",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (ws_task / "src" / "solution.py").write_text("def solve(*args, **kwargs):\n    return None\n", encoding="utf-8")


def run_task(run_root: Path, m: dict, prompt: str, task: str, env: dict) -> None:
    if check_stop(run_root.parent):
        return
    ws_task = run_root / "tasks" / "python" / task
    prepare_task(ws_task, task)
    cmd = [sys.executable, str(AGENT), "--task", str(ws_task), "--tests", str(ws_task / "tests_public" / "test_solution.py"),
           "--cache", str(run_root / "cache"), "--repair-once", "--model", m["id"], "--prompt-variant", VARIANT[prompt]]
    full_env = {k: v for k, v in os.environ.items() if k not in R3_KEYS}
    full_env.update(env)
    full_env["RUN_ROOT"] = str(run_root)
    p = subprocess.run(cmd, capture_output=True, text=True, env=full_env)
    if p.returncode != 0:
        print(f"[r3] agent failed on {run_root.name} {task}: {p.stderr.strip()[-300:]}", file=sys.stderr)


def generate(run_root: Path, m: dict, prompt: str, rep: int, tasks: list[str], defaults: dict, jobs: int,
             budget_usd: float | None, spent_elsewhere: float) -> None:
    done = {"n": 0}
    lock = threading.Lock()

    def after_task() -> None:
        if STOP.is_set():      # tasks skipped during a stop are not progress
            return
        with lock:
            done["n"] += 1
            tick = done["n"] % CKPT_EVERY == 0
        if tick:
            try:
                ck = write_checkpoint(run_root, m, prompt, rep, tasks, "running")
            except Exception as exc:  # a progress file must never stop a paid run
                print(f"[r3] checkpoint write failed: {exc}", file=sys.stderr)
                return
            if budget_usd is not None and spent_elsewhere + ck["cost_usd"] >= budget_usd:
                request_stop(f"budget of {budget_usd} USD reached")

    def pending(reissue: bool) -> list[str]:
        st = task_state(read_events(run_root))
        todo = []
        for t in tasks:
            s = st.get(t)
            if s and s["complete"]:
                continue
            if s and not reissue and not s["no_program"]:
                # an attempt was started and left unfinished: restart the task from scratch
                reissue_task(t, "incomplete_attempt")
            todo.append(t)
        return todo

    def reissue_task(t: str, reason: str) -> None:
        for f in (run_root / "cache" / cache_key(t, m["id"], prompt),
                  run_root / "cache" / "attempt1" / cache_key(t, m["id"], prompt)):
            f.unlink(missing_ok=True)
        log_driver(run_root, task_id=t, event="driver_reissue", reason=reason)

    def run_all(todo: list[str], timeout_s: float, workers: int | None = None) -> None:
        env = model_env(m, defaults, timeout_s)
        with cf.ThreadPoolExecutor(max_workers=workers or min(jobs, m.get("max_jobs") or jobs)) as ex:
            list(ex.map(lambda t: (run_task(run_root, m, prompt, t, env), after_task()), todo))

    todo = pending(reissue=False)
    print(f"[r3] {run_root.name}: {len(todo)} of {len(tasks)} tasks to generate")
    run_all(todo, defaults["timeout_s"])
    if STOP.is_set():
        return
    for wait_s in REISSUE_WAITS_S:
        st = task_state(read_events(run_root))
        missing = [t for t in tasks if not st.get(t, {}).get("complete")]
        if not missing:
            break
        print(f"[r3] {run_root.name}: {len(missing)} tasks hit a provider error; waiting {wait_s} s, then reissuing")
        if STOP.wait(wait_s) or check_stop(run_root.parent):
            return
        for t in missing:
            reissue_task(t, "repair_api_error" if st.get(t, {}).get("repair_api_error") else "no_program")
        run_all(missing, defaults["reissue_timeout_s"], workers=1)
        if STOP.is_set():
            return


def run_suite(task: str, suite: str, solution: Path, work_root: Path) -> bool:
    """Grade one program against one suite in an isolated directory (same staging as the r2 regrade)."""
    dest = work_root / f"{task}_{suite}_{os.getpid()}_{abs(hash(str(solution))) % 10**8}"
    if dest.exists():
        shutil.rmtree(dest)
    (dest / "src").mkdir(parents=True)
    for f in (TASKS / task / "src").glob("*.py"):
        shutil.copy(f, dest / "src" / f.name)
    shutil.copy(solution, dest / "src" / "solution.py")
    (dest / "tests").mkdir()
    for f in (TASKS / task / suite).glob("*.py"):
        shutil.copy(f, dest / "tests" / f.name)
    (dest / "conftest.py").write_text("import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\n", encoding="utf-8")
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--disable-warnings", "-p", "no:cacheprovider", "tests"],
                           cwd=dest, capture_output=True, text=True, timeout=180,
                           env={**os.environ, "PYTHONHASHSEED": "0"})
        passed = p.returncode == 0
    except subprocess.TimeoutExpired:
        passed = False
    shutil.rmtree(dest, ignore_errors=True)
    return passed


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def grade_task(run_root: Path, m: dict, prompt: str, task: str, st: dict) -> dict:
    key = cache_key(task, m["id"], prompt)
    final = run_root / "cache" / key
    first = run_root / "cache" / "attempt1" / key
    rec = {f: "" for f in GRADE_FIELDS}
    # a first attempt that stopped at the output limit is graded as no program, also when a
    # reissue made before this rule existed left a program in the cache
    absent = bool(st.get("model_no_program")) or not final.exists()
    rec.update(task=task, program_present=not absent,
               repair_attempted=bool(st.get("repair_attempted")) and not st.get("model_no_program"))
    if absent:
        rec.update(attempt1_public_pass=False, attempt1_hidden_pass=False, final_public_pass=False,
                   final_hidden_pass=False, final_hidden_pass_regrade=False)
        return rec
    work = SCRATCH / run_root.name
    rec["sha256_final"] = sha(final)
    rec["final_public_pass"] = run_suite(task, "tests_public", final, work)
    rec["final_hidden_pass"] = run_suite(task, "tests_hidden", final, work)
    rec["final_hidden_pass_regrade"] = run_suite(task, "tests_hidden", final, work)
    if first.exists():
        rec["sha256_attempt1"] = sha(first)
        if first.read_bytes() == final.read_bytes():
            rec["attempt1_public_pass"], rec["attempt1_hidden_pass"] = rec["final_public_pass"], rec["final_hidden_pass"]
        else:
            rec["attempt1_public_pass"] = run_suite(task, "tests_public", first, work)
            rec["attempt1_hidden_pass"] = run_suite(task, "tests_hidden", first, work)
    return rec


def grade(run_root: Path, m: dict, prompt: str, tasks: list[str], workers: int) -> None:
    st = task_state(read_events(run_root))
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(lambda t: grade_task(run_root, m, prompt, t, st.get(t, {})), tasks))
    with open(run_root / "grades.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=GRADE_FIELDS)
        w.writeheader()
        w.writerows(rows)
    shutil.rmtree(SCRATCH / run_root.name, ignore_errors=True)
    n = len(rows)
    present = sum(1 for r in rows if r["program_present"])
    a1 = sum(1 for r in rows if r["attempt1_hidden_pass"] is True)
    fin = sum(1 for r in rows if r["final_hidden_pass"] is True)
    rep = sum(1 for r in rows if r["repair_attempted"])
    dis = sum(1 for r in rows if r["final_hidden_pass"] != r["final_hidden_pass_regrade"])
    print(f"[r3] {run_root.name}: programs {present}/{n}, initial hidden pass {a1}, final hidden pass {fin}, "
          f"repairs {rep}, regrade disagreements {dis}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=None, help="slugs from configs/r3_panel.json, or panel, bridge, candidate, all")
    ap.add_argument("--prompts", nargs="+", default=["std"], choices=["std", "sec"])
    ap.add_argument("--reps", nargs="+", type=int, default=[1])
    ap.add_argument("--task-set", default="all", choices=["all", "v1", "v2"])
    ap.add_argument("--tasks", nargs="*", default=None, help="explicit task ids; overrides --task-set")
    ap.add_argument("--jobs", type=int, default=4, help="tasks generated in parallel within one run")
    ap.add_argument("--grade-workers", type=int, default=8)
    ap.add_argument("--plan", action="store_true", help="print the runs and exit without calling anything")
    ap.add_argument("--grade-only", action="store_true")
    ap.add_argument("--no-grade", action="store_true")
    ap.add_argument("--out-subdir", default=None, help="write runs under .agent_runs/<name>/ (checks and dry runs)")
    ap.add_argument("--budget-usd", type=float, default=None,
                    help="pause when the cost logged over all runs in the runs directory reaches this amount")
    ap.add_argument("--no-archive", action="store_true", help="do not write checkpoints/r3 archives")
    ap.add_argument("--pause", action="store_true", help="ask running drivers to stop after the calls in flight")
    ap.add_argument("--resume", action="store_true", help="clear the pause and start the last command again")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--name", default="main", help="name of this group of runs (one driver process per name)")
    ap.add_argument("--detach", action="store_true", help="start as a separate process that outlives the terminal")
    ap.add_argument("--order", default="model", choices=["model", "rep"],
                    help="rep = finish repetition k for every model before repetition k+1")
    a = ap.parse_args()

    base = runs_dir(a.out_subdir)
    last_cmd = base / f"r3_command_{a.name}.json"
    if a.pause:
        base.mkdir(parents=True, exist_ok=True)
        pause_file(base).write_text(utc_now() + "\n", encoding="utf-8")
        print(f"pause requested: {pause_file(base)}. Running drivers stop after the calls in flight.")
        return
    if a.status:
        print_status(base)
        return
    if a.resume:
        if "OPENROUTER_API_KEY" not in os.environ:
            sys.exit("OPENROUTER_API_KEY not set (set -a; . ./.env; set +a)")
        pause_file(base).unlink(missing_ok=True)
        files = command_files(base)
        if not files:
            sys.exit("pause cleared; no earlier command recorded, start the run with the usual arguments")
        for cf_ in files:
            c = json.loads(cf_.read_text())
            if alive(c.get("pid")):
                print(f"group {c['name']}: still running (pid {c['pid']}), left alone")
                continue
            pid = launch_detached(base, c["name"], c["argv"])
            print(f"group {c['name']}: resumed as pid {pid}")
        return
    if not a.models:
        sys.exit("--models is required")

    defaults, models = load_panel()
    chosen = select_models(models, a.models)
    tasks = a.tasks or {"all": v1_ids() + v2_ids(), "v1": v1_ids(), "v2": v2_ids()}[a.task_set]
    for t in tasks:
        if not (TASKS / t / "tests_public").exists() or not (TASKS / t / "tests_hidden").exists():
            sys.exit(f"{t} has no public/hidden split")
    runs = [(m, p, k) for m in chosen for p in a.prompts for k in a.reps]
    if a.order == "rep":
        runs = [(m, p, k) for k in a.reps for m in chosen for p in a.prompts]
    if a.plan:
        for m, p, k in runs:
            print(f"r3-{m['slug']}-{p}-rep{k}  {m['id']}  only={m['provider_only']}  seed={m.get('seed')}  "
                  f"reasoning={m.get('reasoning')}  omit_temperature={bool(m.get('omit_temperature'))}")
        print(f"{len(runs)} runs x {len(tasks)} tasks")
        return
    if not a.grade_only and "OPENROUTER_API_KEY" not in os.environ:
        sys.exit("OPENROUTER_API_KEY not set (set -a; . ./.env; set +a)")
    base.mkdir(parents=True, exist_ok=True)
    if pause_file(base).exists():
        sys.exit(f"pause flag is set ({pause_file(base)}); use --resume, or remove it")
    argv = [x for x in sys.argv[1:] if x != "--detach"]
    if a.detach:
        prev = json.loads(last_cmd.read_text()) if last_cmd.exists() else {}
        if alive(prev.get("pid")):
            sys.exit(f"group {a.name} is already running (pid {prev['pid']})")
        pid = launch_detached(base, a.name, argv)
        print(f"group {a.name}: started as pid {pid}; log {base / 'logs' / (a.name + '.log')}")
        return
    if not a.grade_only:
        last_cmd.write_text(json.dumps({"name": a.name, "argv": argv, "pid": os.getpid(), "started_utc": utc_now()},
                                       indent=2) + "\n", encoding="utf-8")
    signal.signal(signal.SIGINT, lambda *_: request_stop("interrupt signal"))
    signal.signal(signal.SIGTERM, lambda *_: request_stop("terminate signal"))
    for m, p, k in runs:
        if check_stop(base):
            break
        run_root = base / f"r3-{m['slug']}-{p}-rep{k}"
        ck_path = run_root / "checkpoint.json"
        if ck_path.exists() and not a.grade_only:
            ck = json.loads(ck_path.read_text())
            if ck.get("status") == "graded" and ck.get("tasks_total") == len(tasks) == ck.get("tasks_complete"):
                print(f"[r3] {run_root.name}: already finished and graded, skipped")
                continue
        if not a.grade_only:
            spent_elsewhere = sum(run_cost(r) for r in all_runs(base) if r != run_root)
            if a.budget_usd is not None and spent_elsewhere + run_cost(run_root) >= a.budget_usd:
                request_stop(f"budget of {a.budget_usd} USD reached")
                break
            generate(run_root, m, p, k, tasks, defaults, a.jobs, a.budget_usd, spent_elsewhere)
            if STOP.is_set():
                ck = write_checkpoint(run_root, m, p, k, tasks, "paused")
                if not a.no_archive:
                    archive_run(run_root, base, partial=True)
                print(f"[r3] {run_root.name}: paused at {ck['tasks_complete']}/{ck['tasks_total']} tasks")
                break
            write_checkpoint(run_root, m, p, k, tasks, "generated")
        if not a.no_grade:
            grade(run_root, m, p, tasks, a.grade_workers)
            st = task_state(read_events(run_root))
            whole = all(st.get(t, {}).get("complete") for t in tasks)
            write_checkpoint(run_root, m, p, k, tasks, "graded" if whole else "incomplete")
            if not whole:
                print(f"[r3] {run_root.name}: some tasks still have no finished attempt; rerun the command to reissue them")
            if not a.no_archive:
                archive_run(run_root, base, partial=not whole)
    if STOP.is_set():
        print(f"[r3] stopped: {STOP_REASON['why']}. Nothing is lost; run with --resume to continue.")


if __name__ == "__main__":
    main()
