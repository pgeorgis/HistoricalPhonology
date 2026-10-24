#!/usr/bin/env bash
set -eou pipefail

curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/openapi.json | grep 200 || exit 1
