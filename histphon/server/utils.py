import importlib
import os
import hashlib

from pathlib import Path
from types import ModuleType

from fastapi import HTTPException

from histphon.constants import CONCEPT_LABEL
from histphon.server.paths import get_dataset_files, get_source_files, root_path


def get_dataset_names(root_path: Path) -> list[str]:
    result = []
    for directory_in_datasets in os.listdir(root_path / "datasets"):
        if os.path.isdir(
                os.path.join(root_path, "datasets", directory_in_datasets)
        ) and not directory_in_datasets.startswith("__"):
            try:
                get_dataset_files(directory_in_datasets)
                get_dataset_module(directory_in_datasets)
            except FileNotFoundError:
                continue
            result.append(directory_in_datasets)
    return result


def validate_dataset_name(dataset: str, root_path: Path) -> None:
    datasets = get_dataset_names(root_path)
    if dataset not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")


def get_dataset_data_file_path(dataset: str, root_path: Path) -> str:
    data_path = os.path.abspath(
        os.path.join(root_path, "datasets", dataset, "data", f"{dataset}Reconstruction.csv")
    )
    if not os.path.exists(data_path) or not os.path.isfile(data_path):
        raise HTTPException(status_code=404, detail="Data file not found for this dataset.")
    return data_path

def get_dataset_module(dataset: str):
    module_name = f"datasets.{dataset}.{dataset}Reconstruction"
    try:
        module = importlib.import_module(module_name,  module_name)
    except ModuleNotFoundError:
        raise HTTPException(status_code=404, detail="Reconstruction script could not be loaded for this dataset.")
    return module


def get_ancestor_tree(module: ModuleType) -> dict:
    ancestral_tree = module.ancestral_tree
    if not ancestral_tree:
        raise HTTPException(status_code=404, detail="Ancestral tree not found in the reconstruction script.")
    return ancestral_tree


def get_dataset_test_params(dataset: str) -> tuple[dict, str]:
    validate_dataset_name(dataset, root_path)
    data_file_path = get_dataset_data_file_path(dataset, root_path)

    module = get_dataset_module(dataset)
    ancestral_tree = get_ancestor_tree(module)

    return ancestral_tree, data_file_path

def get_dataset_concepts(dataset: str) -> list[str]:
    """The distinct concepts of a dataset's data file, in file order."""
    validate_dataset_name(dataset, root_path)
    data_file_path = get_dataset_data_file_path(dataset, root_path)
    with open(data_file_path, 'r', encoding='utf-8-sig') as f:
        lines = [line.strip() for line in f if line.strip()]
    columns = lines[0].split(',')
    concept_index = columns.index(CONCEPT_LABEL)
    concepts = (line.split(',')[concept_index] for line in lines[1:])
    return list(dict.fromkeys(concept for concept in concepts if concept))

def get_context_hash(dataset: str) -> str:
    files_to_hash = get_dataset_files(dataset) + get_source_files()
    hasher = hashlib.sha1()
    for path in files_to_hash:
        with open(path, 'rb') as f:
            hasher.update(f.read())
    return hasher.hexdigest()
