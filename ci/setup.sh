#!/usr/bin/env bash
set -eou pipefail

python3.14 -m venv .venv
source .venv/bin/activate

python3 -m pip install --upgrade pip setuptools
pip install -r requirements.txt
git submodule update --init --recursive
