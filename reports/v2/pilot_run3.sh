#!/bin/zsh
# Waits for pilot_run2.sh, reruns DeepSeek on the 39 tasks that hit an APIConnectionError
# window on 2026-09-04 (task253 to task290 and task324), then rebuilds the report.
cd "<repository>" || exit 1
while pgrep -f pilot_run2.sh >/dev/null; do sleep 60; done
set -a; . ./.env; set +a
export PATH="$PWD/.venv/bin:$PATH"
.venv/bin/python -u scripts/ext/v2_pilot.py --models deepseek/deepseek-chat-v3-0324 --tasks $(seq -f 'task%g' 253 290 | tr '\n' ' ') task324
.venv/bin/python -u scripts/ext/v2_pilot.py --report-only
echo "[pilot] run3 finished"
