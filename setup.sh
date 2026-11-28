#!/usr/bin/env bash
# Set up a development environment for HistoricalPhonology with uv.
#
# Usage: ./setup.sh [--server]
#   --server   also install the REST API dependencies (FastAPI, uvicorn)
#
# Creates .venv/ in the project root from pyproject.toml and uv.lock,
# and fetches the phonUtils git submodule.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

SYNC_ARGS=()
for arg in "$@"; do
    case "$arg" in
        --server) SYNC_ARGS+=(--extra server) ;;
        -h|--help)
            sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *)
            echo "Unknown option: $arg" >&2
            exit 1
            ;;
    esac
done

if ! command -v uv >/dev/null 2>&1; then
    echo "uv is not installed. Install it with one of:" >&2
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh" >&2
    echo "  brew install uv" >&2
    echo "See https://docs.astral.sh/uv/getting-started/installation/" >&2
    exit 1
fi

echo "==> Fetching git submodules"
git submodule update --init --recursive

echo "==> Installing Python and dependencies with uv"
# uv downloads the Python version from .python-version if it is not available locally
uv sync "${SYNC_ARGS[@]+"${SYNC_ARGS[@]}"}"

echo
echo "Setup complete. Run commands through uv, e.g.:"
echo "  uv run python datasets/Romance/RomanceReconstruction.py -l Italian"
echo "or activate the environment first with: source .venv/bin/activate"
