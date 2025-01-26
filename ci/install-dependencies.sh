#!/usr/bin/env bash
set -eou pipefail

PYTHON_VERSION="3.12"
export DEBIAN_FRONTEND=noninteractive

# for macOS and Alpine, only install python3.12 and gfortran
OS_TYPE=$(uname -s)
if [ "$OS_TYPE" == "Darwin" ]; then
    brew install python@3.12 gfortran
elif [ "$OS_TYPE" == "Linux" ]; then
    if [ -f "/etc/alpine-release" ]; then
        apk add --no-cache python3 gfortran
    else
        echo "Unsupported OS."
        exit 1
    fi
fi
