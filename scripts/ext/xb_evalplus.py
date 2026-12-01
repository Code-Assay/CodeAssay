#!/usr/bin/env python3
"""Cross-benchmark runs on HumanEval+ and MBPP+ for the r3 panel (journal extension).

Each panel model answers every problem of a benchmark once, through the same OpenRouter
route as its CodeAssay r3 runs: the same pinned endpoint, allow_fallbacks false,
require_parameters true, temperature 0, top_p, seed, reasoning setting and a 16,384-token
output limit, all read from configs/r3_panel.json.

The prompt and the post-processing are the benchmark's own, taken from EvalPlus (version
recorded in the run file): one user message, the EvalPlus instruction sentence followed by
the problem prompt in a fenced block, no system message, and `evalplus.sanitize.sanitize`
with the problem's entry point. There is no repair step. Grading is `evalplus.evaluate`,
run on this machine. EvalPlus sets an address-space limit that macOS rejects, so the limit
is switched off with EVALPLUS_MAX_MEMORY_BYTES=-1 unless the variable is already set; the
time limits of EvalPlus stay in force.

Layout   .agent_runs/xb/<dataset>/<slug>/samples.jsonl     sanitized solutions (EvalPlus format)
                                          raw/<task>.txt     unmodified replies
                                          events.jsonl       one record per call
                                          runinfo.json
Resume   a problem already in samples.jsonl is skipped. A provider error is retried with
         waits of 30, 60, 120, 240 and 480 s; a problem that still fails is left out and
         reported, and a rerun of the command tries it again.

Run (EvalPlus lives in its own environment):
    set -a; . ./.env; set +a
    .venv_xb/bin/python scripts/ext/xb_evalplus.py --dataset humaneval --models panel --budget-usd 20
    .venv_xb/bin/python scripts/ext/xb_evalplus.py --dataset humaneval --models panel --grade
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import importlib.metadata
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / ".agent_runs" / "xb"
INSTRUCTION = "Please provide a self-contained Python script that solves the following problem in a markdown code block:"
WAITS = [30, 60, 120, 240, 480]
LOCK = threading.Lock()
STOP = threading.Event()


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def load_dataset(name: str) -> dict:
    from evalplus.data import get_human_eval_plus, get_mbpp_plus
    return get_human_eval_plus() if name == "humaneval" else get_mbpp_plus()


def request_kwargs(m: dict, defaults: dict) -> dict:
    kw: dict = {"max_tokens": defaults["max_output_tokens"], "timeout": defaults["timeout_s"]}
    if not m.get("omit_temperature"):
        kw["temperature"] = defaults["temperature"]
    if m.get("top_p") is not None:
        kw["top_p"] = m["top_p"]
    if m.get("seed") is not None:
        kw["seed"] = m["seed"]
    body: dict = {"provider": {"only": m["provider_only"], "allow_fallbacks": False, "require_parameters": True}}
    r = m.get("reasoning")
    if r == "off":
        body["reasoning"] = {"enabled": False}
    elif r == "on":
        body["reasoning"] = {"enabled": True}
    elif r:
        body["reasoning"] = {"effort": r}
    kw["extra_body"] = body
    return kw


def spent(out: Path) -> float:
    total = 0.0
    f = out / "events.jsonl"
    if f.exists():
        for line in open(f, encoding="utf-8"):
            total += float(json.loads(line).get("cost_usd") or 0.0)
    return total


def one(client: OpenAI, m: dict, kw: dict, out: Path, task_id: str, task: dict, budget: float | None, state: dict) -> str:
    from evalplus.sanitize import sanitize
    prompt = task["prompt"].strip() + "\n"
    message = INSTRUCTION + f"\n```python\n{prompt.strip()}\n```"
    for attempt, wait in enumerate([0] + WAITS, start=1):
        if STOP.is_set():
            return "stopped"
        if wait:
            time.sleep(wait)
        with LOCK:
            if budget is not None and state["cost"] >= budget:
                STOP.set()
                return "budget"
        ev = {"ts": now(), "task_id": task_id, "model": m["id"], "attempt": attempt}
        t0 = time.monotonic()
        try:
            resp = client.chat.completions.create(model=m["id"], messages=[{"role": "user", "content": message}], **kw)
            d = resp.model_dump()
            choice = (d.get("choices") or [{}])[0]
            text = (choice.get("message") or {}).get("content") or ""
            usage = d.get("usage") or {}
            ev.update(event="api_call", wall_s=round(time.monotonic() - t0, 3), response_id=d.get("id"),
                      finish_reason=choice.get("finish_reason"), serving_provider=d.get("provider"),
                      served_model=d.get("model"), prompt_tokens=usage.get("prompt_tokens"),
                      completion_tokens=usage.get("completion_tokens"),
                      reasoning_tokens=(usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                      cost_usd=usage.get("cost"), raw_text_chars=len(text))
        except Exception as exc:  # provider or network failure: record and retry
            ev.update(event="api_error", wall_s=round(time.monotonic() - t0, 3), error_type=type(exc).__name__,
                      error=str(exc)[:300])
            with LOCK:
                with open(out / "events.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(ev) + "\n")
            continue
        solution = sanitize(text, entrypoint=task["entry_point"])
        ev["solution_chars"] = len(solution)
        with LOCK:
            state["cost"] += float(ev.get("cost_usd") or 0.0)
            (out / "raw" / (task_id.replace("/", "_") + ".txt")).write_text(text, encoding="utf-8")
            with open(out / "events.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(ev) + "\n")
            with open(out / "samples.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({"task_id": task_id, "solution": solution}) + "\n")
        return "ok"
    return "failed"


def generate(dataset: str, m: dict, defaults: dict, jobs: int, budget: float | None, limit: int | None, state: dict) -> None:
    out = BASE / dataset / m["slug"]
    (out / "raw").mkdir(parents=True, exist_ok=True)
    data = load_dataset(dataset)
    done = set()
    if (out / "samples.jsonl").exists():
        done = {json.loads(line)["task_id"] for line in open(out / "samples.jsonl", encoding="utf-8")}
    todo = [t for t in data if t not in done]
    if limit is not None:
        todo = todo[:max(0, limit - len(done))]
    kw = request_kwargs(m, defaults)
    info = {"dataset": dataset, "evalplus_version": importlib.metadata.version("evalplus"), "problems": len(data),
            "model": m["id"], "slug": m["slug"], "request": {k: v for k, v in kw.items()},
            "instruction": INSTRUCTION, "system_message": None, "repair_step": False, "samples_per_problem": 1}
    (out / "runinfo.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"[xb] {dataset} {m['slug']}: {len(todo)} of {len(data)} problems to generate", flush=True)
    if not todo:
        return
    client = OpenAI(api_key=os.environ["OPENROUTER_API_KEY"], base_url="https://openrouter.ai/api/v1")
    workers = max(1, min(jobs, int(m.get("max_jobs", jobs))))
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(lambda t: one(client, m, kw, out, t, data[t], budget, state), todo))
    counts = {k: res.count(k) for k in sorted(set(res))}
    print(f"[xb] {dataset} {m['slug']}: {counts}; cost so far {state['cost']:.4f} USD", flush=True)


def grade(dataset: str, m: dict) -> None:
    out = BASE / dataset / m["slug"]
    samples = out / "samples.jsonl"
    if not samples.exists():
        print(f"[xb] {dataset} {m['slug']}: no samples")
        return
    result = out / "samples_eval_results.json"
    if result.exists():
        result.unlink()
    p = subprocess.run([sys.executable, "-m", "evalplus.evaluate", "--dataset", dataset, "--samples", str(samples),
                        "--i_just_wanna_run"], capture_output=True, text=True, cwd=out,
                       env={**os.environ, "EVALPLUS_MAX_MEMORY_BYTES": os.environ.get("EVALPLUS_MAX_MEMORY_BYTES", "-1")})
    tail = [ln for ln in (p.stdout + p.stderr).splitlines() if "pass@1" in ln or "Error" in ln]
    print(f"[xb] {dataset} {m['slug']}: " + " | ".join(tail[-3:]), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=["humaneval", "mbpp"])
    ap.add_argument("--models", nargs="+", default=["panel"])
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--budget-usd", type=float, default=None, help="stop when this run's logged cost reaches the amount")
    ap.add_argument("--limit", type=int, default=None, help="generate only the first N problems (checks)")
    ap.add_argument("--grade", action="store_true", help="grade the stored samples and exit")
    a = ap.parse_args()
    cfg = json.loads((ROOT / "configs" / "r3_panel.json").read_text())
    models = [m for m in cfg["models"] if m["slug"] in a.models or m["arm"] in a.models]
    if not models:
        sys.exit("no model selected")
    if a.grade:
        for m in models:
            grade(a.dataset, m)
        return
    if "OPENROUTER_API_KEY" not in os.environ:
        sys.exit("OPENROUTER_API_KEY not set (set -a; . ./.env; set +a)")
    state = {"cost": sum(spent(BASE / a.dataset / m["slug"]) for m in cfg["models"])}
    for m in models:
        if STOP.is_set():
            break
        generate(a.dataset, m, cfg["defaults"], a.jobs, a.budget_usd, a.limit, state)
    print(f"[xb] {a.dataset}: cost logged {state['cost']:.4f} USD" + (" (stopped at the budget)" if STOP.is_set() else ""))


if __name__ == "__main__":
    main()
