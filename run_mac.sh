#!/usr/bin/env bash
# Launch Local AI Chat on macOS using the project's .venv (created by setup_mac.sh).
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
    echo "Project Python was not found: $(pwd)/.venv/bin/python" >&2
    echo "Run ./setup_mac.sh first." >&2
    exit 1
fi

exec .venv/bin/python local_chat_app.py "$@"
