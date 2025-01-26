#!/usr/bin/env bash
set -eou pipefail

python3.12 -m venv .venv
source .venv/bin/activate

python -m ensurepip --upgrade
pip install --upgrade pip
pip install --upgrade setuptools
pip install -r requirements.txt

pip install -r phonUtils/requirements.txt
