#!/bin/zsh
cd "<repository>" || exit 1
set -a; . ./.env; set +a
export PATH="$PWD/.venv/bin:$PATH"
export OPENROUTER_PROVIDER_IGNORE=Novita
.venv/bin/python -u scripts/ext/v2_pilot.py --models qwen/qwen3-coder-30b-a3b-instruct
.venv/bin/python -u scripts/ext/v2_pilot.py --models deepseek/deepseek-chat-v3-0324 mistralai/mistral-small-2603 --tasks $(seq -f 'task%g' 374 414 | tr '\n' ' ')
echo "[pilot] run2 finished"
