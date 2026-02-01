#!/usr/bin/env bash
set -eou pipefail

source .venv/bin/activate

fastapi run histphon/server/main.py --forwarded-allow-ips="*"
