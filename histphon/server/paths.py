import os
from pathlib import Path

file_dir = Path(os.path.dirname(os.path.abspath(__file__)))
root_path = file_dir.parent.parent.resolve()
phonUtils_path = (root_path / "phonUtils").resolve()
datasets_path = (root_path / "datasets").resolve()
source_path = (root_path / "histphon").resolve()

def get_dataset_files(dataset: str) -> list[Path]:
    dataset_path = datasets_path / dataset
    module_path = dataset_path / f"{dataset}Reconstruction.py"
    transforms_path = dataset_path / "transforms"
    input_data_path = dataset_path / "data" / f"{dataset}Reconstruction.csv"
    if not module_path.exists() or not module_path.is_file():
        raise FileNotFoundError(f"Reconstruction script not found for dataset '{dataset}'.")
    if not transforms_path.exists() or not transforms_path.is_dir():
        raise FileNotFoundError(f"Transforms directory not found for dataset '{dataset}'.")
    if not input_data_path.exists() or not input_data_path.is_file():
        raise FileNotFoundError(f"Data file not found for dataset '{dataset}'.")
    return [module_path, input_data_path] + list(transforms_path.glob("*.py"))

def get_phonUtils_source_files() -> list[Path]:
    result = []
    for dirpath, _, file in phonUtils_path.walk():
        for filename in file:
            if filename.endswith(".py") and not filename.startswith("__"):
                result.append(Path(dirpath) / filename)
    return result

def get_source_files() -> list[Path]:
    # exclude __init__.py and server-related files
    result = []
    for dirpath, dirname, file in source_path.walk():
        for filename in file:
            if (filename.endswith(".py")
                    and not filename.startswith("__")
                    and "server" not in dirname):
                result.append(dirpath / filename)
    # sort files to ensure consistent order
    result.extend(get_phonUtils_source_files())

    return sorted(result)
