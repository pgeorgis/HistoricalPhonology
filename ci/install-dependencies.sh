#!/usr/bin/env bash
set -eou pipefail

# for macOS and Alpine, only install python3.12 and gfortran
OS_TYPE=$(uname -s)
if [ "$OS_TYPE" == "Darwin" ]; then
    brew install python@3.12 gfortran
elif [ "$OS_TYPE" == "Linux" ]; then
    if [ -f "/etc/alpine-release" ]; then
        apk add --no-cache build-base linux-headers gfortran git python3 python3-dev
    else
        echo "Unsupported OS."
        exit 1
    fi
fi
