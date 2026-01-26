#!/usr/bin/env bash
set -eou pipefail

source .venv/bin/activate

python3 -m histphon.server.generate_openapi
