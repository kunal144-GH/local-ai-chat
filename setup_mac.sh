#!/usr/bin/env bash
# One-time macOS setup: checks Python and Tk, creates .venv, installs dependencies.
# Usage: ./setup_mac.sh            (or PYTHON=/opt/homebrew/bin/python3.12 ./setup_mac.sh)
set -euo pipefail

cd "$(dirname "$0")"
PYTHON_BIN="${PYTHON:-python3}"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    echo "Python was not found. Install it with: brew install python@3.12 python-tk@3.12" >&2
    exit 1
fi

if ! "$PYTHON_BIN" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "Python 3.10 or newer is required. Found: $("$PYTHON_BIN" --version)" >&2
    exit 1
fi

if ! "$PYTHON_BIN" -c 'import tkinter' >/dev/null 2>&1; then
    version="$("$PYTHON_BIN" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
    echo "This Python has no Tk support (tkinter). With Homebrew, run:" >&2
    echo "    brew install python-tk@${version}" >&2
    exit 1
fi

if [ ! -x .venv/bin/python ]; then
    "$PYTHON_BIN" -m venv .venv
fi
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if ! command -v ollama >/dev/null 2>&1 \
    && [ ! -x /Applications/Ollama.app/Contents/Resources/ollama ]; then
    echo
    echo "Ollama is not installed. Install it with: brew install ollama"
    echo "or download it from https://ollama.com/download/mac"
fi

echo
echo "Setup complete. Start the app with: ./run_mac.sh"
