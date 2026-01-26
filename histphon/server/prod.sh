#!/usr/bin/env bash
set -eou pipefail

fastapi run histphon/server/main.py --forwarded-allow-ips="*"
