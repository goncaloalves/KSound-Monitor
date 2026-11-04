#!/usr/bin/env bash
# Build KSound-Monitor as a standalone PyInstaller executable.
#
# Usage:
#   ./packaging/pyinstaller/build.sh
#
# Works both in an AUR chroot (PySide6 + PyInstaller installed via makedepends)
# and in a local development checkout (auto-creates venv if needed).
#
# Output: dist/ksound-monitor/

set -euo pipefail

SPEC_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SPEC_DIR/../.." && pwd)"

cd "$PROJECT_ROOT"

# --- Dependency check & venv setup (only needed for manual builds) ---
if ! python -c "import PySide6" 2>/dev/null || ! command -v pyinstaller &>/dev/null; then
    echo "Checking virtual environment for PySide6 / PyInstaller..."

    VENV_DIR=""
    for d in .venv venv; do
        if [ -f "$d/bin/python" ]; then
            VENV_DIR="$d"
            break
        fi
    done

    if [ -z "$VENV_DIR" ]; then
        VENV_DIR=".venv"
        echo "Creating $VENV_DIR ..."
        python -m venv "$VENV_DIR"
    fi

    source "$VENV_DIR/bin/activate"

    if ! python -c "import PySide6" 2>/dev/null; then
        echo "Installing project and build dependencies into $VENV_DIR ..."
        pip install -e "$PROJECT_ROOT"
    fi
fi

# Install PyInstaller if missing
if ! command -v pyinstaller &>/dev/null; then
    if [ -n "${VIRTUAL_ENV:-}" ]; then
        pip install pyinstaller
    else
        echo "PyInstaller is required. Install it and try again."
        echo "  pip install pyinstaller"
        exit 1
    fi
fi

# --- Build ---
echo "Building KSound-Monitor executable with PyInstaller ..."
pyinstaller "$SPEC_DIR/ksound-monitor.spec"

echo ""
echo "Done. Output directory: $PROJECT_ROOT/dist/ksound-monitor/"
echo "Run with: ./dist/ksound-monitor/ksound-monitor"
