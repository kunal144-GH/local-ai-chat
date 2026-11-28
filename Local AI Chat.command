#!/usr/bin/env bash
# Double-click launcher for macOS (the counterpart of "Local AI Chat.bat").
cd "$(dirname "$0")" || exit 1

if [ ! -x .venv/bin/python ]; then
    echo "Project Python was not found: $(pwd)/.venv/bin/python"
    echo "Run ./setup_mac.sh first."
    read -r -p "Press Return to close."
    exit 1
fi

nohup .venv/bin/python local_chat_app.py >/dev/null 2>&1 &
disown
