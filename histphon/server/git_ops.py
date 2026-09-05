import inspect
import subprocess
from pathlib import Path

from fastapi import HTTPException

from histphon.reconstruction import Lect
from histphon.server.paths import datasets_path, root_path
from histphon.server.utils import get_dataset_test_params
from histphon.test_reconstruction import Args, run_test


def run_git(*args: str) -> str:
    result = subprocess.run(
        ['git', '-C', str(root_path), *args],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise HTTPException(status_code=500, detail=f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def resolve_rule_file_path(lect: str, tips: dict[str, Lect]) -> Path:
    lect_object = tips[lect]
    if not lect_object.innovations:
        raise HTTPException(status_code=500, detail=f"'{lect}' has no innovations to locate its rule file from.")
    source_file = inspect.getsourcefile(lect_object.innovations[0])
    if source_file is None:
        raise HTTPException(status_code=500, detail=f"Could not resolve the source file for '{lect}'.")
    return Path(source_file).resolve()


def regenerate_and_stage_logs(dataset: str, closure: set[str]) -> None:
    tree, data_path = get_dataset_test_params(dataset)
    dataset_test_dir = datasets_path / dataset / 'test'
    run_test(
        Args(file=data_path, langs=sorted(closure), log_to_file=True),
        ancestral_tree=tree,
        outdir=str(dataset_test_dir),
    )
    for lect in closure:
        log_dir = dataset_test_dir / lect
        if log_dir.exists():
            run_git('add', str(log_dir))


def stage_rule_change(dataset: str, lect: str, closure: set[str], rule_file: Path) -> None:
    regenerate_and_stage_logs(dataset, closure)
    run_git('add', str(rule_file))


def commit_rule_change(dataset: str, lect: str, closure: set[str], rule_file: Path, message: str) -> None:
    stage_rule_change(dataset, lect, closure, rule_file)
    run_git('commit', '-m', message)
