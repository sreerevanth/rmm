#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$ROOT/.venv"
PYTHON="$VENV/bin/python"
PIP="$VENV/bin/pip"

echo ""
echo " RMM - Revanth Multi-Model Orchestration"
echo " ========================================="
echo ""

if [ ! -f "$PYTHON" ]; then
    echo " First run detected. Starting setup..."
    echo ""

    SYS_PYTHON=""
    for cmd in python3 python; do
        if command -v "$cmd" &>/dev/null; then
            SYS_PYTHON="$cmd"
            break
        fi
    done

    if [ -z "$SYS_PYTHON" ]; then
        echo " ERROR: Python not found. Install Python 3.9+ first."
        exit 1
    fi

    echo " Found: $($SYS_PYTHON --version)"
    "$SYS_PYTHON" -m venv "$VENV"
    "$PIP" install --upgrade pip -q
    "$PIP" install -r "$ROOT/requirements.txt" -q
    echo ""
    "$PYTHON" "$ROOT/installer/setup_wizard.py"
fi

exec "$PYTHON" -m rmm_cli.main "$@"
