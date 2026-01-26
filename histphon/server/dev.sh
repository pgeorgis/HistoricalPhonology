#!/usr/bin/env bash
set -eou pipefail

source .venv/bin/activate

fastapi dev histphon/server/main.py
