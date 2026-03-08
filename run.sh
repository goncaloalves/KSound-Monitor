#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR=""

ensure_venv_ready() {
    local python_bin="$1"

    if ! "$python_bin" -c "import pip" >/dev/null 2>&1; then
        "$python_bin" -m ensurepip --upgrade >/dev/null
    fi

    if ! "$python_bin" -c "import ksound_monitor" >/dev/null 2>&1; then
        "$python_bin" -m pip install --upgrade pip >/dev/null
        "$python_bin" -m pip install -e "$ROOT_DIR"
    fi
}

if [ -d "$ROOT_DIR/.venv" ]; then
    VENV_DIR="$ROOT_DIR/.venv"
elif [ -d "$ROOT_DIR/venv" ]; then
    VENV_DIR="$ROOT_DIR/venv"
else
    VENV_DIR="$ROOT_DIR/.venv"
    python3 -m venv "$VENV_DIR"
fi

if [ ! -x "$VENV_DIR/bin/python" ]; then
    echo "Error: virtual environment is missing Python: $VENV_DIR" >&2
    exit 1
fi

ensure_venv_ready "$VENV_DIR/bin/python"

exec "$VENV_DIR/bin/python" -m ksound_monitor "$@"
