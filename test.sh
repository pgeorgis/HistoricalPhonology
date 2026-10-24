#!/usr/bin/env bash
set -eou pipefail

source .venv/bin/activate

ALL_DATASETS=$(ls datasets | grep -vE '__')

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <dataset-name>"
    echo

    echo "Available datasets:"
    echo "$ALL_DATASETS"
    exit 1
fi

DATASET_NAME=$1
DATASET_PATH="datasets/${DATASET_NAME}"
DATASET_SCRIPT_PATH="${DATASET_PATH}/${DATASET_NAME}Reconstruction.py"

if [ ! -d "$DATASET_PATH" ]; then
    echo "Dataset $DATASET_NAME does not exist"
    exit 1
fi

python3 "$DATASET_SCRIPT_PATH"

# check if the results haven't changed with git diff in "datasets/$name/test" folder
# if they have, print the diff and fail

CHANGED_FILES=$(git diff --name-only "datasets/${DATASET_NAME}/test")
if [ -n "$CHANGED_FILES" ]; then
    echo "The following result files have changed:"

    git diff "${DATASET_PATH}/test" > "${DATASET_PATH}/test.diff"
    cat "${DATASET_PATH}/test.diff"
    exit 1
fi

echo "All tests passed."
exit 0
