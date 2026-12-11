#!/usr/bin/env bash
# ==============================================================================
# Graph Lord — Python Virtual Environment Setup Script
# ==============================================================================
# Creates a local Python 3 virtual environment (`.venv`), activates it, upgrades
# pip, and installs any packages listed in `requirements.txt` (if present).
#
# Note: Both `compose_melody_json.py` and `build_graph_lord_archive.py` use only
# Python's built-in standard library (`argparse`, `json`, `math`, `re`, `pathlib`,
# `typing`, `zipfile`), so no third-party packages are required out of the box.
#
# Usage:
#   chmod +x setup_env.sh
#   ./setup_env.sh
# ==============================================================================

set -euo pipefail

# Resolve project root (supports running from either project root or tools/)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ "$(basename "$SCRIPT_DIR")" == "tools" ]]; then
    PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
else
    PROJECT_ROOT="$SCRIPT_DIR"
fi

VENV_DIR="$PROJECT_ROOT/.venv"
REQ_FILE="$PROJECT_ROOT/requirements.txt"

# Locate Python 3 executable
if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN="python"
else
    echo "Error: Python 3 is not installed or not on PATH." >&2
    exit 1
fi

echo "Using Python: $($PYTHON_BIN --version)"
echo "Creating virtual environment at: $VENV_DIR"

"$PYTHON_BIN" -m venv "$VENV_DIR"

# Activate virtual environment
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install required packages if requirements.txt exists; otherwise verify stdlib
if [[ -f "$REQ_FILE" ]]; then
    echo "Installing packages from $REQ_FILE..."
    python -m pip install -r "$REQ_FILE"
else
    echo "No requirements.txt found — Graph Lord scripts use only the Python standard library."
fi

echo ""
echo "Setup complete! To activate the environment in your current shell, run:"
echo "  source \"$VENV_DIR/bin/activate\""